"""
用户模型
"""

import enum
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import String, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, SoftDeleteMixin, UUIDMixin


class UserRole(str, enum.Enum):
    """用户角色"""
    ADMIN = "admin"           # 超级管理员
    MANAGER = "manager"        # 知识库管理员
    ENGINEER = "engineer"     # 售前工程师
    VIEWER = "viewer"         # 只读用户


class UserStatus(str, enum.Enum):
    """用户状态"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    BANNED = "banned"


class User(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """用户表"""
    __tablename__ = "users"
    
    # 用户名（唯一）
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    
    # 密码哈希
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # 邮箱
    email: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # 手机号
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    
    # 真实姓名
    real_name: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # 头像
    avatar: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    
    # 角色
    role: Mapped[UserRole] = mapped_column(
        String(20),
        nullable=False,
        default=UserRole.ENGINEER,
    )
    
    # 状态
    status: Mapped[UserStatus] = mapped_column(
        String(20),
        nullable=False,
        default=UserStatus.ACTIVE,
    )
    
    # 最后登录时间
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # 最后登录IP
    last_login_ip: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # 创建者
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    def __repr__(self):
        return f"<User {self.username} - {self.role}>"