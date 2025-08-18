from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.billing import Plan, Subscription
from app.schemas.billing import PlanOut, SubscriptionOut, SubscribeIn
from app.core.config import settings


router = APIRouter()


@router.get("/plans", response_model=list[PlanOut])
def list_plans(db: Session = Depends(get_db)):
    try:
        plans = db.query(Plan).filter(Plan.is_active == True).order_by(Plan.price_monthly).all()
        return plans
    except Exception:
        # table may not exist yet in dev/test
        return []


@router.get("/subscription", response_model=SubscriptionOut | None)
def get_subscription(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        sub = (
            db.query(Subscription)
            .filter(Subscription.user_id == current_user.id)
            .order_by(Subscription.id.desc())
            .first()
        )
        return sub
    except Exception:
        return None


@router.post("/webhooks/stripe")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    if settings.BILLING_PROVIDER != "stripe" or not settings.STRIPE_WEBHOOK_SECRET:
        raise HTTPException(status_code=404, detail="Webhook not configured")
    try:
        import stripe  # type: ignore
    except Exception:
        raise HTTPException(status_code=500, detail="Stripe SDK not installed")

    payload = await request.body()
    sig = request.headers.get("stripe-signature")
    try:
        event = stripe.Webhook.construct_event(
            payload=payload, sig_header=sig, secret=settings.STRIPE_WEBHOOK_SECRET
        )
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid webhook signature")

    # Handle a few key events
    if event["type"] in ("checkout.session.completed", "customer.subscription.created", "customer.subscription.updated", "customer.subscription.deleted"):
        data = event["data"]["object"]
        try:
            from datetime import datetime as _dt
            from datetime import timezone as _tz
            if event["type"] == "checkout.session.completed":
                # Create or update subscription for this user
                session = data
                user_id = session.get("client_reference_id")
                plan_code = (session.get("metadata") or {}).get("plan_code")
                customer_id = session.get("customer")
                sub_id = session.get("subscription")
                if not user_id or not plan_code or not sub_id:
                    return {"ignored": True}
                user_id = int(user_id)
                # Retrieve subscription for period info
                sub = stripe.Subscription.retrieve(sub_id)
                status = sub.get("status", "active")
                cps = sub.get("current_period_start")
                cpe = sub.get("current_period_end")
                cps_dt = _dt.fromtimestamp(cps, tz=_tz.utc) if cps else None
                cpe_dt = _dt.fromtimestamp(cpe, tz=_tz.utc) if cpe else None

                plan = db.query(Plan).filter(Plan.code == plan_code).first()
                if not plan:
                    return {"ignored": True}
                # Cancel existing active
                existing = db.query(Subscription).filter(Subscription.user_id == user_id, Subscription.status == "active").first()
                if existing:
                    existing.status = "canceled"
                    existing.cancel_at_period_end = True
                    db.add(existing)

                new_sub = Subscription(
                    user_id=user_id,
                    plan_id=plan.id,
                    status=status,
                    current_period_start=cps_dt,
                    current_period_end=cpe_dt,
                    cancel_at_period_end=False,
                    provider="stripe",
                    provider_customer_id=customer_id,
                    provider_subscription_id=sub_id,
                )
                db.add(new_sub)
                db.commit()
                return {"ok": True}
            else:
                sub_obj = data
                status = sub_obj.get("status", "active")
                current_period_start = sub_obj.get("current_period_start")
                current_period_end = sub_obj.get("current_period_end")
                sub_id = sub_obj.get("id")
                cps = _dt.fromtimestamp(current_period_start, tz=_tz.utc) if current_period_start else None
                cpe = _dt.fromtimestamp(current_period_end, tz=_tz.utc) if current_period_end else None

                # Update by provider_subscription_id
                sub_rec = db.query(Subscription).filter(Subscription.provider_subscription_id == sub_id).first()
                if sub_rec:
                    sub_rec.status = "canceled" if event["type"] == "customer.subscription.deleted" else status
                    sub_rec.current_period_start = cps
                    sub_rec.current_period_end = cpe
                    sub_rec.cancel_at_period_end = bool(sub_obj.get("cancel_at_period_end", False))
                    db.add(sub_rec)
                    db.commit()
        except Exception:
            pass
    return {"received": True}


@router.post("/subscribe")
def subscribe(payload: SubscribeIn, request: Request, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        plan = db.query(Plan).filter(Plan.code == payload.plan_code, Plan.is_active == True).first()
        if not plan:
            raise HTTPException(status_code=404, detail="Plan not found")

        # If Stripe configured and plan price > 0, create checkout session
        if settings.BILLING_PROVIDER == "stripe" and settings.STRIPE_SECRET_KEY and plan.price_monthly > 0:
            try:
                import stripe  # type: ignore
            except Exception:
                raise HTTPException(status_code=500, detail="Stripe SDK not installed on server")
            stripe.api_key = settings.STRIPE_SECRET_KEY
            price_lookup = None
            if plan.code == "pro":
                price_lookup = settings.STRIPE_PRICE_PRO
            elif plan.code == "team":
                price_lookup = settings.STRIPE_PRICE_TEAM
            if not price_lookup:
                raise HTTPException(status_code=500, detail="Stripe price not configured for plan")

            success_url = f"{settings.FRONTEND_URL}/billing?success=true"
            cancel_url = f"{settings.FRONTEND_URL}/billing?canceled=true"
            session = stripe.checkout.Session.create(
                mode="subscription",
                line_items=[{"price": price_lookup, "quantity": 1}],
                customer_email=getattr(current_user, "email", None),
                client_reference_id=str(getattr(current_user, "id", "")),
                metadata={"plan_code": plan.code},
                success_url=success_url,
                cancel_url=cancel_url,
            )
            return {"checkout_url": session.url}

        # Mock or free plan: directly create/update subscription
        existing = (
            db.query(Subscription)
            .filter(Subscription.user_id == current_user.id, Subscription.status == "active")
            .first()
        )
        if existing:
            existing.cancel_at_period_end = True
            existing.status = "active"
            db.add(existing)

        now = datetime.now(timezone.utc)
        new_sub = Subscription(
            user_id=current_user.id,
            plan_id=plan.id,
            status="active",
            current_period_start=now,
            current_period_end=now + timedelta(days=30),
            cancel_at_period_end=False,
            provider="mock" if settings.BILLING_PROVIDER != "stripe" else "stripe",
        )
        db.add(new_sub)
        db.commit()
        db.refresh(new_sub)
        return new_sub
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=503, detail="Billing not available")


@router.post("/cancel", response_model=SubscriptionOut)
def cancel_subscription(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Cancel subscription at period end (mock or Stripe)."""
    try:
        sub = (
            db.query(Subscription)
            .filter(Subscription.user_id == current_user.id, Subscription.status.in_(["active", "trialing"]))
            .order_by(Subscription.id.desc())
            .first()
        )
        if not sub:
            raise HTTPException(status_code=404, detail="No active subscription")

        if settings.BILLING_PROVIDER == "stripe" and settings.STRIPE_SECRET_KEY and sub.provider_subscription_id:
            try:
                import stripe  # type: ignore
                stripe.api_key = settings.STRIPE_SECRET_KEY
                stripe.Subscription.modify(sub.provider_subscription_id, cancel_at_period_end=True)
            except Exception:
                # fall back to local state update
                pass
        sub.cancel_at_period_end = True
        db.add(sub)
        db.commit()
        db.refresh(sub)
        return sub
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=503, detail="Cancel failed")


@router.post("/resume", response_model=SubscriptionOut)
def resume_subscription(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Resume a subscription that was set to cancel at period end (mock or Stripe)."""
    try:
        sub = (
            db.query(Subscription)
            .filter(Subscription.user_id == current_user.id)
            .order_by(Subscription.id.desc())
            .first()
        )
        if not sub:
            raise HTTPException(status_code=404, detail="No subscription")

        if settings.BILLING_PROVIDER == "stripe" and settings.STRIPE_SECRET_KEY and sub.provider_subscription_id:
            try:
                import stripe  # type: ignore
                stripe.api_key = settings.STRIPE_SECRET_KEY
                stripe.Subscription.modify(sub.provider_subscription_id, cancel_at_period_end=False)
            except Exception:
                pass
        sub.cancel_at_period_end = False
        if sub.status == "canceled":
            sub.status = "active"
        db.add(sub)
        db.commit()
        db.refresh(sub)
        return sub
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=503, detail="Resume failed")


@router.post("/swap", response_model=SubscriptionOut)
def swap_subscription(payload: SubscribeIn, request: Request, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Swap to a different plan. For Stripe, create a Checkout Session; for mock, update immediately."""
    try:
        plan = db.query(Plan).filter(Plan.code == payload.plan_code, Plan.is_active == True).first()
        if not plan:
            raise HTTPException(status_code=404, detail="Plan not found")

        sub = (
            db.query(Subscription)
            .filter(Subscription.user_id == current_user.id)
            .order_by(Subscription.id.desc())
            .first()
        )

        if settings.BILLING_PROVIDER == "stripe" and settings.STRIPE_SECRET_KEY and plan.price_monthly > 0:
            try:
                import stripe  # type: ignore
            except Exception:
                raise HTTPException(status_code=500, detail="Stripe SDK not installed on server")
            stripe.api_key = settings.STRIPE_SECRET_KEY
            price_lookup = None
            if plan.code == "pro":
                price_lookup = settings.STRIPE_PRICE_PRO
            elif plan.code == "team":
                price_lookup = settings.STRIPE_PRICE_TEAM
            if not price_lookup:
                raise HTTPException(status_code=500, detail="Stripe price not configured for plan")

            success_url = f"{settings.FRONTEND_URL}/billing?success=true"
            cancel_url = f"{settings.FRONTEND_URL}/billing?canceled=true"
            session = stripe.checkout.Session.create(
                mode="subscription",
                line_items=[{"price": price_lookup, "quantity": 1}],
                customer_email=getattr(current_user, "email", None),
                client_reference_id=str(getattr(current_user, "id", "")),
                metadata={"plan_code": plan.code},
                success_url=success_url,
                cancel_url=cancel_url,
            )
            return {"checkout_url": session.url}  # type: ignore[return-value]

        # Mock: update in place
        if not sub:
            raise HTTPException(status_code=404, detail="No subscription to swap")
        sub.plan_id = plan.id
        sub.cancel_at_period_end = False
        sub.status = "active"
        db.add(sub)
        db.commit()
        db.refresh(sub)
        return sub
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=503, detail="Swap failed")


@router.post("/portal")
def stripe_portal(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Create a Stripe Billing Portal session for the current user, if Stripe is configured."""
    if settings.BILLING_PROVIDER != "stripe" or not settings.STRIPE_SECRET_KEY:
        raise HTTPException(status_code=404, detail="Stripe not configured")
    try:
        import stripe  # type: ignore
        stripe.api_key = settings.STRIPE_SECRET_KEY
        # Find latest subscription to get customer id
        sub = (
            db.query(Subscription)
            .filter(Subscription.user_id == current_user.id)
            .order_by(Subscription.id.desc())
            .first()
        )
        if not sub or not sub.provider_customer_id:
            raise HTTPException(status_code=404, detail="No Stripe customer found")
        session = stripe.billing_portal.Session.create(
            customer=sub.provider_customer_id,
            return_url=f"{settings.FRONTEND_URL}/billing",
        )
        return {"portal_url": session.url}
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=503, detail="Portal creation failed")
