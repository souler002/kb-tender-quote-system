"""
报价模型
"""

import enum
import uuid
from typing import Optional

from sqlalchemy import String, Text, ARRAY, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, SoftDeleteMixin, UUIDMixin


class QuotationStatus(str, enum.Enum):
    """报价单状态"""
    DRAFT = "draft"
    REVIEWING = "reviewing"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUBMITTED = "submitted"
    ARCHIVED = "archived"


class QuotationVersion(str, enum.Enum):
    """报价版本"""
    BASIC = "basic"
    STANDARD = "standard"
    PREMIUM = "premium"
    CUSTOM = "custom"


class Quotation(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """报价单主表"""
    __tablename__ = "quotations"
    
    # 项目名称
    project_name: Mapped[str] = mapped_column(String(300), nullable=False)
    
    # 客户名称
    customer_name: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    
    # 客户联系人
    customer_contact: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # 客户电话
    customer_phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    
    # 版本
    version: Mapped[QuotationVersion] = mapped_column(
        String(20),
        nullable=False,
        default=QuotationVersion.BASIC,
    )
    
    # 版本名称
    version_name: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # 货币
    currency: Mapped[str] = mapped_column(String(10), nullable=False, default="CNY")
    
    # 小计
    subtotal: Mapped[float] = mapped_column(nullable=False, default=0)
    
    # 折扣金额
    discount_amount: Mapped[float] = mapped_column(nullable=False, default=0)
    
    # 折扣率
    discount_rate: Mapped[Optional[float]] = mapped_column(nullable=True)
    
    # 税额
    tax_amount: Mapped[float] = mapped_column(nullable=False, default=0)
    
    # 税率
    tax_rate: Mapped[float] = mapped_column(nullable=False, default=0.06)
    
    # 总价
    total_amount: Mapped[float] = mapped_column(nullable=False, default=0)
    
    # 状态
    status: Mapped[QuotationStatus] = mapped_column(
        String(20),
        nullable=False,
        default=QuotationStatus.DRAFT,
    )
    
    # 有效期至
    valid_until: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    
    # 备注
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # 创建者
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # 提交时间
    submitted_at: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    
    # 关系
    items: Mapped[list["QuotationItem"]] = relationship(
        "QuotationItem",
        back_populates="quotation",
        cascade="all, delete-orphan",
    )
    
    def __repr__(self):
        return f"<Quotation {self.project_name} - {self.version}>"


class QuotationItem(Base, UUIDMixin, TimestampMixin):
    """报价明细表"""
    __tablename__ = "quotation_items"
    
    # 报价单ID
    quotation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("quotations.id", ondelete="CASCADE"),
        nullable=False,
    )
    
    # 产品ID
    product_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="SET NULL"),
        nullable=True
    )
    
    # 产品名称
    product_name: Mapped[str] = mapped_column(String(200), nullable=False)
    
    # 产品型号
    product_model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # 单位
    unit: Mapped[str] = mapped_column(String(20), nullable=True, default="套")
    
    # 数量
    quantity: Mapped[int] = mapped_column(nullable=False, default=1)
    
    # 单价
    unit_price: Mapped[float] = mapped_column(nullable=False)
    
    # 折扣率
    discount_rate: Mapped[Optional[float]] = mapped_column(nullable=True, default=0)
    
    # 折扣金额
    discount_amount: Mapped[Optional[float]] = mapped_column(nullable=True, default=0)
    
    # 小计
    subtotal: Mapped[float] = mapped_column(nullable=False)
    
    # 备注
    remark: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # 排序
    sort_order: Mapped[int] = mapped_column(nullable=False, default=0)
    
    # 关系
    quotation: Mapped["Quotation"] = relationship("Quotation", back_populates="items")
    
    def __repr__(self):
        return f"<QuotationItem {self.product_name}>"


class QuotationSession(Base, UUIDMixin, TimestampMixin):
    """报价对话会话表"""
    __tablename__ = "quotation_sessions"
    
    # 用户ID
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    
    # 项目名称
    project_name: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    
    # 状态
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="active",
    )  # active, converted, cancelled
    
    # 对话记录
    conversation: Mapped[list[dict]] = mapped_column(
        JSONB,
        nullable=False,
        default=[],
    )
    
    # 推荐产品
    suggested_products: Mapped[list[dict]] = mapped_column(
        JSONB,
        nullable=False,
        default=[],
    )
    
    # 关联的报价单ID
    quotation_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # 结束时间
    ended_at: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    
    def __repr__(self):
        return f"<QuotationSession {self.id}>"


import uuid