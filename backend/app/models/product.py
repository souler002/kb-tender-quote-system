"""
产品模型
"""

import enum
import uuid
from typing import Optional
from sqlalchemy import String, Text, Boolean, ARRAY, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, SoftDeleteMixin, UUIDMixin


class ProductStatus(str, enum.Enum):
    """产品状态"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    DEPRECATED = "deprecated"


class Product(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """产品表"""
    __tablename__ = "products"
    
    # 产品名称
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    
    # 型号
    model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # 类别
    category: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    
    # 子类别
    sub_category: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # 品牌
    brand: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # 供应商
    vendor: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # 规格参数 (JSON)
    specs: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # 产品描述
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # 适用场景
    scenario: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    
    # 产品特点
    features: Mapped[Optional[list[str]]] = mapped_column(ARRAY(String), nullable=True)
    
    # 认证
    certification: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    
    # 状态
    status: Mapped[ProductStatus] = mapped_column(
        String(20),
        nullable=False,
        default=ProductStatus.ACTIVE,
    )
    
    # 向量ID
    embedding_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # 标签
    tags: Mapped[Optional[list[str]]] = mapped_column(ARRAY(String), nullable=True)
    
    # 扩展字段
    extend_fields: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # 创建者
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # 关系
    prices: Mapped[list["ProductPrice"]] = relationship(
        "ProductPrice",
        back_populates="product",
        lazy="selectin",
    )
    
    def __repr__(self):
        return f"<Product {self.name} - {self.model}>"


class ProductPrice(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """产品报价表"""
    __tablename__ = "product_prices"
    
    # 产品ID
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # 价格类型
    price_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )  # standard, discount, custom, cost
    
    # 单价
    unit_price: Mapped[float] = mapped_column(nullable=False)
    
    # 货币
    currency: Mapped[str] = mapped_column(String(10), nullable=False, default="CNY")
    
    # 单位
    unit: Mapped[str] = mapped_column(String(20), nullable=True, default="套")
    
    # 折扣率
    discount_rate: Mapped[Optional[float]] = mapped_column(nullable=True)
    
    # 生效开始日期
    valid_from: Mapped[str] = mapped_column(String(10), nullable=False)
    
    # 生效结束日期
    valid_to: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    
    # 客户等级
    customer_level: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    
    # 区域
    region: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # 项目类型
    project_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # 最小数量
    min_quantity: Mapped[int] = mapped_column(nullable=True, default=1)
    
    # 最大数量
    max_quantity: Mapped[Optional[int]] = mapped_column(nullable=True)
    
    # 价格来源
    price_source: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # 备注
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # 是否有效
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    
    # 创建者
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # 关系
    product: Mapped["Product"] = relationship("Product", back_populates="prices")
    
    def __repr__(self):
        return f"<ProductPrice {self.product_id} - {self.price_type}>"


import uuid  # 确保uuid可用