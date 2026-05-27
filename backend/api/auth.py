"""认证 API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.hash import pbkdf2_sha256

from backend.models import get_db
from backend.models.user import User
from backend.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, MessageResponse
from backend.middleware.auth import create_access_token
from backend.services.audit import audit_log

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/register", response_model=MessageResponse)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == req.username).first()
    if existing:
        raise HTTPException(status_code=409, detail="用户名已被注册")

    user = User(
        username=req.username,
        password_hash=pbkdf2_sha256.hash(req.password),
        role='analyst'
    )
    db.add(user)
    db.commit()
    return MessageResponse(success=True, message="注册成功，请登录")


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == req.username).first()
    if not user or not pbkdf2_sha256.verify(req.password, user.password_hash):
        audit_log(db, '登录失败', None, req.username, {'reason': '账号或密码错误'})
        raise HTTPException(status_code=401, detail="账号或密码错误")

    token = create_access_token({
        "sub": str(user.id),
        "username": user.username,
        "role": user.role
    })
    audit_log(db, '登录成功', {'user_id': user.id, 'username': user.username, 'role': user.role})
    return TokenResponse(
        access_token=token,
        username=user.username,
        role=user.role
    )
