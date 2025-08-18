from datetime import timedelta
from typing import Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    create_refresh_token,
    get_password_hash,
    verify_password,
)
from app.core.security import get_token_id
from app.models.session import SessionToken
from app.models.user import User
from app.schemas.auth import Token, UserCreate, UserResponse
from app.api.deps import get_current_user
import os
import httpx
import hmac, hashlib, base64, json, time, secrets

router = APIRouter()


@router.post("/register", response_model=UserResponse)
def register(user_in: UserCreate, db: Session = Depends(get_db)) -> Any:
    """Register a new user."""
    # Check if user already exists
    user = db.query(User).filter(User.email == user_in.email).first()
    if user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists",
        )
    
    # Create new user
    user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user


@router.post("/login", response_model=Token)
def login(
    db: Session = Depends(get_db),
    form_data: OAuth2PasswordRequestForm = Depends(),
    request: Request = None,
) -> Any:
    """Login user and return access token.

    Supports entering the TOTP code as a suffix with '::' in either the username or password fields
    to work around OAuth2PasswordRequestForm limitations.
    """
    username_raw = form_data.username
    password_raw = form_data.password

    # Extract potential OTP code from password or username suffix
    otp_code: Optional[str] = None
    username = username_raw
    password = password_raw
    if "::" in password_raw:
        password, otp_code = password_raw.split("::", 1)
    elif "::" in username_raw:
        username, otp_code = username_raw.split("::", 1)

    # Authenticate user with cleaned credentials
    user = db.query(User).filter(User.email == username).first()
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user",
        )

    # Enforce 2FA if enabled: require second factor code; if missing or invalid, error with 2FA_required
    if getattr(user, "twofa_enabled", False):
        try:
            import pyotp  # type: ignore
        except Exception:
            raise HTTPException(status_code=503, detail="2FA unavailable")
        if not otp_code or not user.twofa_secret:
            raise HTTPException(status_code=401, detail="two_factor_required")
        totp = pyotp.TOTP(user.twofa_secret)
        if not totp.verify(otp_code, valid_window=1):
            raise HTTPException(status_code=401, detail="two_factor_invalid")

    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": user.email})
    refresh_token = create_refresh_token(data={"sub": user.email})
    # Persist session using refresh token id
    jti = get_token_id(refresh_token)
    ua = request.headers.get("user-agent", "") if request else ""
    # FastAPI/uvicorn may set client host on scope
    try:
        ip = request.client.host if request and request.client else ""
    except Exception:
        ip = ""
    if jti:
        sess = SessionToken(user_id=user.id, token_id=jti, user_agent=ua, ip_address=ip, device=None, is_active=True)
        db.add(sess)
        db.commit()
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "refresh_token": refresh_token,
    }


@router.post("/refresh", response_model=Token)
def refresh_token(
    *,
    db: Session = Depends(get_db),
    form_data: OAuth2PasswordRequestForm = Depends(),
    request: Request = None,
) -> Any:
    """Exchange a refresh token for a new access token.

    Uses the OAuth2 password form's username field to carry the refresh token for simplicity in MVP.
    """
    from app.core.security import verify_token

    refresh_token = form_data.username  # overload username to carry refresh token
    payload = verify_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    email = payload.get("sub")
    user = db.query(User).filter(User.email == email).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user")

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": user.email}, expires_delta=access_token_expires)
    new_refresh_token = create_refresh_token(data={"sub": user.email})
    # Mark old session inactive and create a new one
    from app.core.security import verify_token
    old = verify_token(refresh_token)
    old_jti = (old or {}).get("jti")
    if old_jti:
        s = db.query(SessionToken).filter(SessionToken.user_id == user.id, SessionToken.token_id == old_jti).first()
        if s:
            if not s.is_active:
                raise HTTPException(status_code=401, detail="session_revoked")
            s.is_active = False
            db.add(s)
            db.commit()
    new_jti = get_token_id(new_refresh_token)
    if new_jti:
        ua = request.headers.get("user-agent", "") if request else ""
        try:
            ip = request.client.host if request and request.client else ""
        except Exception:
            ip = ""
        sess = SessionToken(user_id=user.id, token_id=new_jti, is_active=True, user_agent=ua, ip_address=ip)
        db.add(sess)
        db.commit()

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "refresh_token": new_refresh_token,
    }


@router.get("/oauth/google/login")
def google_oauth_login() -> Any:
    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_REDIRECT_URI:
        raise HTTPException(status_code=404, detail="Google OAuth not configured")
    scope = "openid email profile"
    # Stateless state + PKCE derived from state payload
    secret = settings.SECRET_KEY
    payload = {"ts": int(time.time()), "nonce": secrets.token_urlsafe(16)}
    payload_b64 = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
    sig = base64.urlsafe_b64encode(hmac.new(secret.encode(), payload_b64.encode(), hashlib.sha256).digest()).decode().rstrip("=")
    state = f"{payload_b64}.{sig}"
    # PKCE: code_verifier derived from HMAC(secret, payload_b64)
    verifier_bytes = hmac.new(secret.encode(), payload_b64.encode(), hashlib.sha256).digest()
    code_verifier = base64.urlsafe_b64encode(verifier_bytes).decode().rstrip("=")
    challenge = base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode()).digest()).decode().rstrip("=")
    auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={settings.GOOGLE_CLIENT_ID}"
        f"&redirect_uri={settings.GOOGLE_REDIRECT_URI}"
        f"&response_type=code&scope={scope}&access_type=offline&prompt=consent"
        f"&state={state}&code_challenge={challenge}&code_challenge_method=S256"
    )
    return {"auth_url": auth_url}


@router.get("/oauth/google/callback", response_model=Token)
def google_oauth_callback(code: str, state: str | None = None, db: Session = Depends(get_db)) -> Any:
    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET or not settings.GOOGLE_REDIRECT_URI:
        raise HTTPException(status_code=404, detail="Google OAuth not configured")
    # Validate state and derive PKCE verifier
    if not state or "." not in state:
        raise HTTPException(status_code=400, detail="Missing or invalid state")
    try:
        payload_b64, sig = state.split(".", 1)
        expected_sig = base64.urlsafe_b64encode(hmac.new(settings.SECRET_KEY.encode(), payload_b64.encode(), hashlib.sha256).digest()).decode().rstrip("=")
        if not hmac.compare_digest(sig, expected_sig):
            raise HTTPException(status_code=400, detail="Invalid state")
        # Expire after 10 minutes
        payload_json = json.loads(base64.urlsafe_b64decode(payload_b64 + "==").decode())
        ts = int(payload_json.get("ts", 0))
        if int(time.time()) - ts > 600:
            raise HTTPException(status_code=400, detail="State expired")
        verifier_bytes = hmac.new(settings.SECRET_KEY.encode(), payload_b64.encode(), hashlib.sha256).digest()
        code_verifier = base64.urlsafe_b64encode(verifier_bytes).decode().rstrip("=")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=400, detail="State parse failed")
    # Exchange code for tokens
    token_url = "https://oauth2.googleapis.com/token"
    data = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "code": code,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
        "code_verifier": code_verifier,
    }
    try:
        with httpx.Client(timeout=15) as client:
            r = client.post(token_url, data=data)
            r.raise_for_status()
            tokens = r.json()
        # Get userinfo
        idinfo = None
        try:
            with httpx.Client(timeout=15) as client:
                u = client.get("https://openidconnect.googleapis.com/v1/userinfo", headers={"Authorization": f"Bearer {tokens.get('access_token')}"})
                if u.status_code == 200:
                    idinfo = u.json()
        except Exception:
            idinfo = None
        email = (idinfo or {}).get("email") or None
        if not email:
            raise HTTPException(status_code=400, detail="Google profile missing email")
        # Upsert user
        user = db.query(User).filter(User.email == email).first()
        if not user:
            user = User(email=email, hashed_password=get_password_hash(os.urandom(8).hex()))
            db.add(user)
            db.commit()
            db.refresh(user)
        if not user.is_active:
            raise HTTPException(status_code=400, detail="Inactive user")
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(data={"sub": user.email}, expires_delta=access_token_expires)
        refresh_token = create_refresh_token(data={"sub": user.email})
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "refresh_token": refresh_token,
        }
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=503, detail="Google OAuth failed")


# --- 2FA (TOTP) endpoints ---
@router.post("/2fa/setup")
def twofa_setup(*, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        import pyotp  # type: ignore
        import base64
    except Exception:
        raise HTTPException(status_code=500, detail="2FA not available on server")
    if getattr(current_user, "twofa_enabled", False) and getattr(current_user, "twofa_secret", None):
        # Already enabled; return existing provisioning URL for convenience
        totp = pyotp.TOTP(current_user.twofa_secret)
        uri = totp.provisioning_uri(name=current_user.email, issuer_name=settings.PROJECT_NAME)
        return {"secret": current_user.twofa_secret, "otpauth_url": uri}
    # Create a new secret
    secret = pyotp.random_base32()
    current_user.twofa_secret = secret
    db.add(current_user)
    db.commit()
    totp = pyotp.TOTP(secret)
    uri = totp.provisioning_uri(name=current_user.email, issuer_name=settings.PROJECT_NAME)
    return {"secret": secret, "otpauth_url": uri}


class _TwoFAVerifyIn:
    code: str


@router.post("/2fa/enable")
def twofa_enable(code: str, *, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        import pyotp  # type: ignore
    except Exception:
        raise HTTPException(status_code=500, detail="2FA not available on server")
    if not current_user.twofa_secret:
        raise HTTPException(status_code=400, detail="2FA not initialized")
    totp = pyotp.TOTP(current_user.twofa_secret)
    if not totp.verify(code, valid_window=1):
        raise HTTPException(status_code=400, detail="Invalid code")
    current_user.twofa_enabled = True
    db.add(current_user)
    db.commit()
    return {"enabled": True}


@router.post("/2fa/disable")
def twofa_disable(code: str, *, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        import pyotp  # type: ignore
    except Exception:
        raise HTTPException(status_code=500, detail="2FA not available on server")
    if not current_user.twofa_secret:
        raise HTTPException(status_code=400, detail="2FA not enabled")
    totp = pyotp.TOTP(current_user.twofa_secret)
    if not totp.verify(code, valid_window=1):
        raise HTTPException(status_code=400, detail="Invalid code")
    current_user.twofa_enabled = False
    current_user.twofa_secret = None  # type: ignore
    db.add(current_user)
    db.commit()
    return {"enabled": False}
