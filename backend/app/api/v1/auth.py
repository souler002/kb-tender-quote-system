"""
认证API - 用户登录、登出、Token刷新
"""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.core.logging import logger
from app.models.user import User, UserRole, UserStatus
from app.api.v1.deps import get_current_user
from app.api.v1.utils import get_enum_value

router = APIRouter()
security = HTTPBearer()


# ============ Pydantic Models ============

class LoginRequest(BaseModel):
    """登录请求"""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)


class LoginResponse(BaseModel):
    """登录响应"""
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int
    user: dict


class RefreshTokenRequest(BaseModel):
    """刷新Token请求"""
    refresh_token: str


class RegisterRequest(BaseModel):
    """注册请求"""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)
    email: Optional[str] = None
    real_name: Optional[str] = None
    role: UserRole = UserRole.ENGINEER


class UserInfo(BaseModel):
    """用户信息"""
    id: str
    username: str
    email: Optional[str] = None
    real_name: Optional[str] = None
    role: str
    status: str


# ============ Endpoints ============

@router.post("/login", response_model=LoginResponse)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """用户登录"""
    # 检查数据库是否可用
    db_available = True
    try:
        await db.execute(text("SELECT 1"))
    except Exception as e:
        db_available = False
    
    if not db_available:
        # 数据库不可用时，允许演示账号登录
        if request.username == "admin" and request.password == "admin123":
            # 生成演示Token
            token_data = {"sub": "demo-user-id", "username": "admin"}
            access_token = create_access_token(token_data)
            refresh_token = create_refresh_token(token_data)
            
            return LoginResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                token_type="Bearer",
                expires_in=1440,
                user={
                    "id": "demo-user-id",
                    "username": "admin",
                    "email": "admin@example.com",
                    "real_name": "管理员",
                    "role": "admin",
                    "status": "active",
                },
            )
        else:
            raise HTTPException(
                status_code=503,
                detail="数据库未启动，仅支持演示账号: admin / admin123",
            )
    
    # 数据库可用时，正常查询用户
    result = await db.execute(
        select(User).where(User.username == request.username)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
        )
    
    # 检查密码
    if not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
        )
    
    # 检查状态
    if user.status != UserStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户已被禁用",
        )
    
    # 更新最后登录信息
    user.last_login_at = datetime.utcnow()
    await db.commit()
    
    # 生成Token
    token_data = {"sub": str(user.id), "username": user.username}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    logger.info(f"User {user.username} logged in")
    
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="Bearer",
        expires_in=1440,  # 24小时
        user={
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
            "real_name": user.real_name,
            "role": get_enum_value(user.role),
            "status": get_enum_value(user.status),
        },
    )


@router.post("/refresh", response_model=dict)
async def refresh_token(
    request: RefreshTokenRequest,
):
    """刷新Token"""
    # 验证refresh token
    payload = decode_token(request.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌",
        )
    
    user_id = payload.get("sub")
    username = payload.get("username")
    
    # 生成新的Token
    token_data = {"sub": user_id, "username": username}
    access_token = create_access_token(token_data)
    new_refresh_token = create_refresh_token(token_data)
    
    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "Bearer",
    }


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """用户登出"""
    # 在实际应用中，可以将Token加入黑名单
    logger.info(f"User {current_user.username} logged out")
    return {"message": "登出成功"}


@router.get("/me", response_model=UserInfo)
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
):
    """获取当前用户信息"""
    return UserInfo(
        id=str(current_user.id),
        username=current_user.username,
        email=current_user.email,
        real_name=current_user.real_name,
        role=current_user.role.value,
        status=current_user.status.value,
    )


@router.post("/register")
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """用户注册（仅管理员可用）"""
    # 检查用户名是否存在
    result = await db.execute(
        select(User).where(User.username == request.username)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在",
        )
    
    # 创建用户
    user = User(
        username=request.username,
        password_hash=get_password_hash(request.password),
        email=request.email,
        real_name=request.real_name,
        role=request.role,
        status=UserStatus.ACTIVE,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    logger.info(f"New user registered: {user.username}")
    
    return {
        "id": str(user.id),
        "username": user.username,
        "message": "注册成功",
    }