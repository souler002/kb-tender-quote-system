"""
数据库模型包
"""

from app.models.base import Base, TimestampMixin, SoftDeleteMixin, UUIDMixin
from app.models.user import User, UserRole, UserStatus
from app.models.product import Product, ProductPrice, ProductStatus
from app.models.tender import (
    TenderTask,
    TenderAnalysis,
    HistoricalTender,
    TenderDocument,
    DocumentVersion,
    TenderStatus,
    TenderPriority,
    HistoricalTenderStatus,
)
from app.models.quotation import (
    Quotation,
    QuotationItem,
    QuotationSession,
    QuotationStatus,
    QuotationVersion,
)

__all__ = [
    "Base",
    "TimestampMixin",
    "SoftDeleteMixin",
    "UUIDMixin",
    "User",
    "UserRole",
    "UserStatus",
    "Product",
    "ProductPrice",
    "ProductStatus",
    "TenderTask",
    "TenderAnalysis",
    "HistoricalTender",
    "TenderDocument",
    "DocumentVersion",
    "TenderStatus",
    "TenderPriority",
    "HistoricalTenderStatus",
    "Quotation",
    "QuotationItem",
    "QuotationSession",
    "QuotationStatus",
    "QuotationVersion",
]