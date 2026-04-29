"""
API路由包
"""

from fastapi import APIRouter

from app.api.v1 import auth, users, products, tenders, quotations

# 主路由
router = APIRouter()

# 注册子路由
router.include_router(auth.router, prefix="/auth", tags=["认证"])
router.include_router(users.router, prefix="/users", tags=["用户"])
router.include_router(products.router, prefix="/products", tags=["产品"])
router.include_router(tenders.router, prefix="/tenders", tags=["标书"])
router.include_router(quotations.router, prefix="/quotations", tags=["报价"])