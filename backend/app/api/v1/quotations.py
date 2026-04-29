"""
报价管理API
"""

from typing import Optional, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.logging import logger
from app.models.user import User
from app.models.quotation import (
    Quotation,
    QuotationItem,
    QuotationStatus,
    QuotationVersion,
)
from app.models.product import Product
from app.api.v1.deps import get_current_user
from app.api.v1.utils import get_enum_value

router = APIRouter()


# ============ Pydantic Models ============

class QuotationItemCreate(BaseModel):
    """报价明细创建请求"""
    product_id: Optional[UUID] = None
    product_name: str
    product_model: Optional[str] = None
    unit: str = "套"
    quantity: int = 1
    unit_price: float
    discount_rate: Optional[float] = 0
    remark: Optional[str] = None


class QuotationCreate(BaseModel):
    """报价单创建请求"""
    project_name: str
    customer_name: Optional[str] = None
    customer_contact: Optional[str] = None
    customer_phone: Optional[str] = None
    version: QuotationVersion = QuotationVersion.BASIC
    version_name: Optional[str] = None
    currency: str = "CNY"
    tax_rate: float = 0.06
    valid_until: Optional[str] = None
    notes: Optional[str] = None
    items: List[QuotationItemCreate]


class QuotationItemResponse(BaseModel):
    """报价明细响应"""
    id: str
    product_id: Optional[str] = None
    product_name: str
    product_model: Optional[str] = None
    unit: str
    quantity: int
    unit_price: float
    discount_rate: Optional[float] = None
    subtotal: float
    remark: Optional[str] = None


class QuotationResponse(BaseModel):
    """报价单响应"""
    id: str
    project_name: str
    customer_name: Optional[str] = None
    customer_contact: Optional[str] = None
    customer_phone: Optional[str] = None
    version: str
    version_name: Optional[str] = None
    currency: str
    subtotal: float
    discount_amount: float
    discount_rate: Optional[float] = None
    tax_amount: float
    tax_rate: float
    total_amount: float
    status: str
    valid_until: Optional[str] = None
    notes: Optional[str] = None
    created_by: Optional[str] = None
    created_at: str
    items: List[QuotationItemResponse]


class QuotationListResponse(BaseModel):
    """报价单列表响应"""
    total: int
    page: int
    page_size: int
    items: List[QuotationResponse]


# ============ Helper Functions ============

def calculate_quotation(quotation: Quotation):
    """计算报价单金额"""
    subtotal = 0
    for item in quotation.items:
        item_subtotal = item.quantity * item.unit_price
        if item.discount_rate:
            item_subtotal *= (1 - item.discount_rate)
        item.subtotal = item_subtotal
        subtotal += item_subtotal
    
    quotation.subtotal = subtotal
    
    # 计算折扣后金额
    after_discount = subtotal
    if quotation.discount_rate:
        after_discount = subtotal * (1 - quotation.discount_rate)
        quotation.discount_amount = subtotal - after_discount
    
    # 计算税额
    quotation.tax_amount = after_discount * quotation.tax_rate
    
    # 计算总价
    quotation.total_amount = after_discount + quotation.tax_amount


# ============ Endpoints ============

@router.get("", response_model=QuotationListResponse)
async def list_quotations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    project_name: Optional[str] = None,
    customer_name: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取报价单列表"""
    query = select(Quotation).where(Quotation.deleted_at.is_(None))
    
    if status:
        query = query.where(Quotation.status == status)
    if project_name:
        query = query.where(Quotation.project_name.contains(project_name))
    if customer_name:
        query = query.where(Quotation.customer_name.contains(customer_name))
    
    # 统计
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # 分页
    query = query.options(selectinload(Quotation.items))
    query = query.order_by(Quotation.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    quotations = result.scalars().all()
    
    return QuotationListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[
            QuotationResponse(
                id=str(q.id),
                project_name=q.project_name,
                customer_name=q.customer_name,
                customer_contact=q.customer_contact,
                customer_phone=q.customer_phone,
                version=get_enum_value(q.version),
                version_name=q.version_name,
                currency=q.currency,
                subtotal=q.subtotal,
                discount_amount=q.discount_amount,
                discount_rate=q.discount_rate,
                tax_amount=q.tax_amount,
                tax_rate=q.tax_rate,
                total_amount=q.total_amount,
                status=get_enum_value(q.status),
                valid_until=q.valid_until,
                notes=q.notes,
                created_by=str(q.created_by) if q.created_by else None,
                created_at=q.created_at.isoformat(),
                items=[
                    QuotationItemResponse(
                        id=str(item.id),
                        product_id=str(item.product_id) if item.product_id else None,
                        product_name=item.product_name,
                        product_model=item.product_model,
                        unit=item.unit,
                        quantity=item.quantity,
                        unit_price=item.unit_price,
                        discount_rate=item.discount_rate,
                        subtotal=item.subtotal,
                        remark=item.remark,
                    )
                    for item in q.items
                ],
            )
            for q in quotations
        ],
    )


@router.get("/{quotation_id}", response_model=QuotationResponse)
async def get_quotation(
    quotation_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取报价单详情"""
    result = await db.execute(
        select(Quotation)
        .options(selectinload(Quotation.items))
        .where(Quotation.id == quotation_id)
    )
    quotation = result.scalar_one_or_none()
    
    if not quotation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="报价单不存在",
        )
    
    return QuotationResponse(
        id=str(quotation.id),
        project_name=quotation.project_name,
        customer_name=quotation.customer_name,
        customer_contact=quotation.customer_contact,
        customer_phone=quotation.customer_phone,
        version=get_enum_value(quotation.version),
        version_name=quotation.version_name,
        currency=quotation.currency,
        subtotal=quotation.subtotal,
        discount_amount=quotation.discount_amount,
        discount_rate=quotation.discount_rate,
        tax_amount=quotation.tax_amount,
        tax_rate=quotation.tax_rate,
        total_amount=quotation.total_amount,
        status=get_enum_value(quotation.status),
        valid_until=quotation.valid_until,
        notes=quotation.notes,
        created_by=str(quotation.created_by) if quotation.created_by else None,
        created_at=quotation.created_at.isoformat(),
        items=[
            QuotationItemResponse(
                id=str(item.id),
                product_id=str(item.product_id) if item.product_id else None,
                product_name=item.product_name,
                product_model=item.product_model,
                unit=item.unit,
                quantity=item.quantity,
                unit_price=item.unit_price,
                discount_rate=item.discount_rate,
                subtotal=item.subtotal,
                remark=item.remark,
            )
            for item in quotation.items
        ],
    )


@router.post("", response_model=QuotationResponse)
async def create_quotation(
    request: QuotationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建报价单"""
    # 创建报价单
    quotation = Quotation(
        project_name=request.project_name,
        customer_name=request.customer_name,
        customer_contact=request.customer_contact,
        customer_phone=request.customer_phone,
        version=request.version,
        version_name=request.version_name,
        currency=request.currency,
        tax_rate=request.tax_rate,
        valid_until=request.valid_until,
        notes=request.notes,
        status=QuotationStatus.DRAFT,
        created_by=current_user.id,
    )
    db.add(quotation)
    await db.flush()  # 获取ID
    
    # 创建报价明细
    for idx, item_data in enumerate(request.items):
        item = QuotationItem(
            quotation_id=quotation.id,
            product_id=item_data.product_id,
            product_name=item_data.product_name,
            product_model=item_data.product_model,
            unit=item_data.unit,
            quantity=item_data.quantity,
            unit_price=item_data.unit_price,
            discount_rate=item_data.discount_rate or 0,
            sort_order=idx,
        )
        db.add(item)
    
    await db.flush()
    
    # 加载明细并计算
    result = await db.execute(
        select(Quotation)
        .options(selectinload(Quotation.items))
        .where(Quotation.id == quotation.id)
    )
    quotation = result.scalar_one()
    calculate_quotation(quotation)
    
    await db.commit()
    await db.refresh(quotation)
    
    logger.info(f"Quotation created by {current_user.username}: {quotation.project_name}")
    
    return QuotationResponse(
        id=str(quotation.id),
        project_name=quotation.project_name,
        customer_name=quotation.customer_name,
        customer_contact=quotation.customer_contact,
        customer_phone=quotation.customer_phone,
        version=get_enum_value(quotation.version),
        version_name=quotation.version_name,
        currency=quotation.currency,
        subtotal=quotation.subtotal,
        discount_amount=quotation.discount_amount,
        discount_rate=quotation.discount_rate,
        tax_amount=quotation.tax_amount,
        tax_rate=quotation.tax_rate,
        total_amount=quotation.total_amount,
        status=get_enum_value(quotation.status),
        valid_until=quotation.valid_until,
        notes=quotation.notes,
        created_by=str(quotation.created_by) if quotation.created_by else None,
        created_at=quotation.created_at.isoformat(),
        items=[
            QuotationItemResponse(
                id=str(item.id),
                product_id=str(item.product_id) if item.product_id else None,
                product_name=item.product_name,
                product_model=item.product_model,
                unit=item.unit,
                quantity=item.quantity,
                unit_price=item.unit_price,
                discount_rate=item.discount_rate,
                subtotal=item.subtotal,
                remark=item.remark,
            )
            for item in quotation.items
        ],
    )


@router.put("/{quotation_id}")
async def update_quotation(
    quotation_id: UUID,
    request: QuotationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新报价单"""
    result = await db.execute(
        select(Quotation)
        .options(selectinload(Quotation.items))
        .where(Quotation.id == quotation_id)
    )
    quotation = result.scalar_one_or_none()
    
    if not quotation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="报价单不存在",
        )
    
    if quotation.status != QuotationStatus.DRAFT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只有草稿状态的报价单可以修改",
        )
    
    # 更新主表字段
    quotation.project_name = request.project_name
    quotation.customer_name = request.customer_name
    quotation.customer_contact = request.customer_contact
    quotation.customer_phone = request.customer_phone
    quotation.version = request.version
    quotation.version_name = request.version_name
    quotation.currency = request.currency
    quotation.tax_rate = request.tax_rate
    quotation.valid_until = request.valid_until
    quotation.notes = request.notes
    
    # 删除旧的明细
    for item in quotation.items:
        await db.delete(item)
    
    # 创建新的明细
    for idx, item_data in enumerate(request.items):
        item = QuotationItem(
            quotation_id=quotation.id,
            product_id=item_data.product_id,
            product_name=item_data.product_name,
            product_model=item_data.product_model,
            unit=item_data.unit,
            quantity=item_data.quantity,
            unit_price=item_data.unit_price,
            discount_rate=item_data.discount_rate or 0,
            sort_order=idx,
        )
        db.add(item)
    
    await db.flush()
    
    # 重新计算
    result = await db.execute(
        select(Quotation)
        .options(selectinload(Quotation.items))
        .where(Quotation.id == quotation.id)
    )
    quotation = result.scalar_one()
    calculate_quotation(quotation)
    
    await db.commit()
    
    return {"message": "报价单已更新"}


@router.delete("/{quotation_id}")
async def delete_quotation(
    quotation_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除报价单"""
    result = await db.execute(
        select(Quotation).where(Quotation.id == quotation_id)
    )
    quotation = result.scalar_one_or_none()
    
    if not quotation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="报价单不存在",
        )
    
    # 软删除
    from datetime import datetime
    quotation.deleted_at = datetime.utcnow()
    await db.commit()
    
    return {"message": "报价单已删除"}


# ============ AI Quote Chat ============

@router.post("/chat")
async def chat_quote(
    message: str,
    project_name: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    AI对话式报价
    用户描述需求，AI推荐产品并生成报价草稿
    """
    # TODO: 实现AI对话报价逻辑
    # 1. 解析用户消息中的产品需求
    # 2. 从产品库匹配产品
    # 3. 生成推荐产品和报价草稿
    
    return {
        "session_id": "demo-session-id",
        "response": {
            "suggested_products": [
                {
                    "product_id": "demo-product-id",
                    "name": "示例产品",
                    "reason": "根据需求推荐",
                    "quantity": 1,
                }
            ],
            "quotation_draft": {
                "items": [],
                "estimated_total": 0,
            },
        },
        "message": "感谢您的需求描述。我已理解您需要XXX产品。根据我们的产品库，我为您推荐以下产品...",
    }