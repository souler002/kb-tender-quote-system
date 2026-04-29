"""
初始化数据库 - 创建表和默认用户
"""

import asyncio
import uuid
from datetime import datetime

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.security import get_password_hash
from app.models.base import Base
from app.models import *  # 导入所有模型


async def init_db_and_create_admin():
    """初始化数据库并创建管理员用户"""
    
    # 创建引擎
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=True,
    )
    
    async with engine.begin() as conn:
        # 删除并重新创建所有表
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
        print("[OK] Database tables created")
    
    # 创建会话
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        # 创建管理员用户
        admin = User(
            id=uuid.uuid4(),
            username="admin",
            password_hash=get_password_hash("admin123"),
            email="admin@example.com",
            real_name="Admin",
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        session.add(admin)
        
        # 创建测试工程师用户
        engineer = User(
            id=uuid.uuid4(),
            username="engineer",
            password_hash=get_password_hash("engineer123"),
            email="engineer@example.com",
            real_name="Sales Engineer",
            role=UserRole.ENGINEER,
            status=UserStatus.ACTIVE,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        session.add(engineer)
        
        await session.commit()
        print("[OK] Default users created")
        print("   - admin / admin123 (admin)")
        print("   - engineer / engineer123 (engineer)")
    
    await engine.dispose()
    print("[OK] Database initialization complete!")


if __name__ == "__main__":
    asyncio.run(init_db_and_create_admin())