"""
标书与应标模型
"""

import enum
import uuid
from typing import Optional

from sqlalchemy import String, Text, BigInteger, ARRAY, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, SoftDeleteMixin, UUIDMixin


class TenderStatus(str, enum.Enum):
    """应标任务状态"""
    PENDING = "pending"
    ANALYZING = "analyzing"
    GENERATING = "generating"
    REVIEWING = "reviewing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TenderPriority(str, enum.Enum):
    """任务优先级"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class HistoricalTenderStatus(str, enum.Enum):
    """历史标书状态"""
    WON = "won"
    LOST = "lost"
    WITHDRAWN = "withdrawn"
    PENDING = "pending"


class TenderTask(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """应标任务表"""
    __tablename__ = "tender_tasks"
    
    # 标书名称
    tender_name: Mapped[str] = mapped_column(String(300), nullable=False)
    
    # 标书编号
    tender_no: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # 招标文件路径
    source_file_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    
    # 文件哈希
    file_hash: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    
    # 行业
    industry: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    
    # 项目类型
    project_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # 预算金额
    estimated_amount: Mapped[Optional[float]] = mapped_column(nullable=True)
    
    # 截止日期
    deadline: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    
    # 状态
    status: Mapped[TenderStatus] = mapped_column(
        String(20),
        nullable=False,
        default=TenderStatus.PENDING,
    )
    
    # 优先级
    priority: Mapped[str] = mapped_column(
        String(20),
        nullable=True,
        default="normal",
    )
    
    # 负责人
    assigned_to: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # 创建者
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # 完成时间
    completed_at: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    
    # 关系
    analysis: Mapped[Optional["TenderAnalysis"]] = relationship(
        "TenderAnalysis",
        back_populates="task",
        uselist=False,
    )
    documents: Mapped[list["TenderDocument"]] = relationship(
        "TenderDocument",
        back_populates="task",
    )
    
    def __repr__(self):
        return f"<TenderTask {self.tender_name}>"


class TenderAnalysis(Base, UUIDMixin, TimestampMixin):
    """标书解析结果表"""
    __tablename__ = "tender_analysis"
    
    # 任务ID
    task_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tender_tasks.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    
    # 项目概况
    project_overview: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # 技术要求
    technical_requirements: Mapped[list[dict]] = mapped_column(
        JSONB,
        nullable=False,
        default=[],
    )
    
    # 商务要求
    business_requirements: Mapped[list[dict]] = mapped_column(
        JSONB,
        nullable=False,
        default=[],
    )
    
    # 资质要求
    credential_requirements: Mapped[list[dict]] = mapped_column(
        JSONB,
        nullable=False,
        default=[],
    )
    
    # 评分标准
    score_criteria: Mapped[list[dict]] = mapped_column(
        JSONB,
        nullable=False,
        default=[],
    )
    
    # 合规性检查结果
    compliance_check: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # 解析置信度
    parsing_confidence: Mapped[Optional[float]] = mapped_column(nullable=True)
    
    # 解析错误
    parsing_errors: Mapped[Optional[list[dict]]] = mapped_column(JSONB, nullable=True)
    
    # 是否人工校验
    human_verified: Mapped[bool] = mapped_column(nullable=False, default=False)
    
    # 校验人
    verified_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # 校验时间
    verified_at: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    
    # 关系
    task: Mapped["TenderTask"] = relationship("TenderTask", back_populates="analysis")
    
    def __repr__(self):
        return f"<TenderAnalysis {self.task_id}>"


class HistoricalTender(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """历史标书表"""
    __tablename__ = "historical_tenders"
    
    # 标题
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    
    # 标书编号
    tender_no: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # 行业
    industry: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    
    # 项目类型
    project_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # 金额区间
    amount_range: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # 金额
    amount: Mapped[Optional[float]] = mapped_column(nullable=True)
    
    # 客户名称
    customer_name: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    
    # 中标率
    winning_rate: Mapped[Optional[float]] = mapped_column(nullable=True)
    
    # 状态
    status: Mapped[HistoricalTenderStatus] = mapped_column(
        String(20),
        nullable=False,
    )
    
    # 文件路径
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    
    # 文件哈希
    file_hash: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    
    # 文件大小
    file_size: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    
    # 页数
    page_count: Mapped[Optional[int]] = mapped_column(nullable=True)
    
    # 标签
    tags: Mapped[Optional[list[str]]] = mapped_column(ARRAY(String), nullable=True)
    
    # 摘要
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # 关键需求
    key_requirements: Mapped[Optional[list[dict]]] = mapped_column(JSONB, nullable=True)
    
    # 中标因素
    winning_factors: Mapped[Optional[list[str]]] = mapped_column(ARRAY(String), nullable=True)
    
    # 向量ID
    embedding_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # 扩展字段
    extend_fields: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # 创建者
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    def __repr__(self):
        return f"<HistoricalTender {self.title}>"


class TenderDocument(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """应标文档表"""
    __tablename__ = "tender_documents"
    
    # 任务ID
    task_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tender_tasks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    # 文档类型
    doc_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )  # technical, business, deviation, combined
    
    # 标题
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    
    # 内容 (HTML)
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # 内容 (JSON)
    content_json: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # 版本
    version: Mapped[int] = mapped_column(nullable=False, default=1)
    
    # 状态
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="draft",
    )  # draft, reviewing, approved, rejected, submitted
    
    # 审核人
    approved_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # 审核时间
    approved_at: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    
    # 拒绝原因
    rejection_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # 导出次数
    export_count: Mapped[int] = mapped_column(nullable=False, default=0)
    
    # 创建者
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # 提交时间
    submitted_at: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    
    # 关系
    task: Mapped["TenderTask"] = relationship("TenderTask", back_populates="documents")
    
    def __repr__(self):
        return f"<TenderDocument {self.title}>"


class DocumentVersion(Base, UUIDMixin, TimestampMixin):
    """文档版本历史表"""
    __tablename__ = "document_versions"
    
    # 文档ID
    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tender_documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    # 版本号
    version: Mapped[int] = mapped_column(nullable=False)
    
    # 内容 (HTML)
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # 内容 (JSON)
    content_json: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # 变更摘要
    change_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # 创建者
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    def __repr__(self):
        return f"<DocumentVersion {self.document_id} v{self.version}>"


import uuid