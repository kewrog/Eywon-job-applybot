from __future__ import annotations
from typing import Any, Optional, List
import json
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.core.crypto import encrypt_json, decrypt_json
from app.models import ProviderConnection, ProviderPolicy
from app.schemas.provider import (
    ProviderConnectionCreate,
    ProviderConnectionOut,
    ProviderConnectionUpdate,
    ProviderPolicyCreate,
    ProviderPolicyOut,
    ProviderPolicyUpdate,
)

router = APIRouter()


@router.get("/", response_model=List[ProviderConnectionOut])
def list_connections(
    *,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
    owner_type: Optional[str] = Query(None),
    owner_id: Optional[int] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
) -> Any:
    # For MVP, filter by user_id only
    rows = (
        db.query(ProviderConnection)
        .filter(ProviderConnection.user_id == current_user.id)
    .order_by(ProviderConnection.id.desc())
    .offset(skip)
    .limit(limit)
    .all()
    )
    return rows

@router.post("/", response_model=ProviderConnectionOut)
def create_connection(
    *,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
    body: ProviderConnectionCreate,
):
    # Encrypt credentials JSON
    ciphertext, nonce = encrypt_json(json.dumps(body.credentials))
    row = ProviderConnection(
        user_id=current_user.id,
        provider_name=body.provider_name,
        account_label=body.account_label,
        credentials_ciphertext=ciphertext,
        credentials_nonce=nonce,
        is_active=True,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.patch("/{connection_id}", response_model=ProviderConnectionOut)
def update_connection(
    *,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
    connection_id: int,
    body: ProviderConnectionUpdate,
):
    row = db.query(ProviderConnection).filter(
        ProviderConnection.id == connection_id,
        ProviderConnection.user_id == current_user.id,
    ).first()
    if not row:
        raise HTTPException(status_code=404, detail="Connection not found")
    if body.account_label is not None:
        row.account_label = body.account_label
    if body.is_active is not None:
        row.is_active = body.is_active
    if body.credentials is not None:
        ciphertext, nonce = encrypt_json(json.dumps(body.credentials))
        row.credentials_ciphertext = ciphertext
        row.credentials_nonce = nonce
    db.commit()
    db.refresh(row)
    return row


@router.delete("/{connection_id}", status_code=204)
def delete_connection(
    *,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
    connection_id: int,
):
    row = db.query(ProviderConnection).filter(
        ProviderConnection.id == connection_id,
        ProviderConnection.user_id == current_user.id,
    ).first()
    if not row:
        raise HTTPException(status_code=404, detail="Connection not found")
    # Cascade delete policies for this connection
    db.query(ProviderPolicy).filter(ProviderPolicy.connection_id == row.id).delete()
    db.delete(row)
    db.commit()
    return None


@router.get("/policies", response_model=List[ProviderPolicyOut])
def list_policies(
    *,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
    connection_id: Optional[int] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
):
    q = db.query(ProviderPolicy).join(ProviderConnection).filter(ProviderConnection.user_id == current_user.id)
    if connection_id:
        q = q.filter(ProviderPolicy.connection_id == connection_id)
    return q.order_by(ProviderPolicy.id.desc()).offset(skip).limit(limit).all()


@router.post("/policies", response_model=ProviderPolicyOut)
def create_policy(
    *,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
    body: ProviderPolicyCreate,
):
    # ensure connection belongs to user
    conn = db.query(ProviderConnection).filter(
        ProviderConnection.id == body.connection_id,
        ProviderConnection.user_id == current_user.id,
    ).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    row = ProviderPolicy(
        connection_id=body.connection_id,
        policy_type=body.policy_type,
        policy_json=json.dumps(body.policy_json or {}),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.patch("/policies/{policy_id}", response_model=ProviderPolicyOut)
def update_policy(
    *,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
    policy_id: int,
    body: ProviderPolicyUpdate,
):
    row = db.query(ProviderPolicy).join(ProviderConnection).filter(
        ProviderPolicy.id == policy_id,
        ProviderConnection.user_id == current_user.id,
    ).first()
    if not row:
        raise HTTPException(status_code=404, detail="Policy not found")
    if body.policy_type is not None:
        row.policy_type = body.policy_type
    if body.policy_json is not None:
        row.policy_json = json.dumps(body.policy_json)
    db.commit()
    db.refresh(row)
    return row


@router.delete("/policies/{policy_id}", status_code=204)
def delete_policy(
    *,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
    policy_id: int,
):
    row = db.query(ProviderPolicy).join(ProviderConnection).filter(
        ProviderPolicy.id == policy_id,
        ProviderConnection.user_id == current_user.id,
    ).first()
    if not row:
        raise HTTPException(status_code=404, detail="Policy not found")
    db.delete(row)
    db.commit()
    return None


@router.post("/test")
def test_connection(
    *,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
    connection_id: int,
):
    # Very lightweight test: decrypt and return provider_name only
    conn = db.query(ProviderConnection).filter(
        ProviderConnection.id == connection_id,
        ProviderConnection.user_id == current_user.id,
    ).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    try:
        _ = decrypt_json(conn.credentials_ciphertext, conn.credentials_nonce)
    except Exception:
        raise HTTPException(status_code=400, detail="Decryption failed; invalid credentials or key")
    return {"ok": True, "provider": conn.provider_name}
