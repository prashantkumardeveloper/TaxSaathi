"""Authentication and Demo Login API routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.models.entities import User
from app.schemas.tax import AuthLoginRequest, AuthRegisterRequest
from app.services.demo_data import ensure_demo_seed

router = APIRouter(prefix="/auth", tags=["auth"])


def _serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "pan_masked": user.pan_masked,
        "employer_name": user.employer_name,
        "age_category": user.age_category,
        "employment_type": user.employment_type,
        "city_tier": user.city_tier,
        "financial_year": user.financial_year,
        "preferred_regime": user.preferred_regime,
        "is_demo": user.is_demo,
        "auto_delete_hours": user.auto_delete_hours,
    }


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: AuthRegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")

    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name.strip(),
        hashed_password=hash_password(payload.password),
        city_tier=payload.city_tier,
        age_category=payload.age_category,
        is_demo=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(user.id)
    return {"access_token": token, "token_type": "bearer", "user": _serialize_user(user)}


@router.post("/login")
def login(payload: AuthLoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    token = create_access_token(user.id)
    return {"access_token": token, "token_type": "bearer", "user": _serialize_user(user)}


@router.post("/demo-login")
def demo_login(db: Session = Depends(get_db)):
    demo_user = ensure_demo_seed(db)
    token = create_access_token(demo_user.id)
    return {"access_token": token, "token_type": "bearer", "user": _serialize_user(demo_user)}
