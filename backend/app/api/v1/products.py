"""
产品管理API
"""

from typing import Optional, List
from uuid import UUID
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.logging import logger
from app.models.user import User, UserRole
from app.models.product import Product, ProductPrice, ProductStatus
from app.api.v1.deps import get_current_user
from app.api.v1.utils import get_enum_value

router = APIRouter()


# ============ Pydantic Models ============

class ProductCreate(BaseModel):
    """创建产品请求"""
    name: str = Field(..., min_length=1, max_length=200)
    model: Optional[str] = None
    category: Optional[str] = None
    sub_category: Optional[str] = None
    brand: Optional[str] = None
    vendor: Optional[str] = None
    specs: Optional[dict] = None
    description: Optional[str] = None
    scenario: Optional[str] = None
    features: Optional[List[str]] = None
    certification: Optional[str] = None
    tags: Optional[List[str]] = None


class ProductUpdate(BaseModel):
    """更新产品请求"""
    name: Optional[str] = None
    model: Optional[str] = None
    category: Optional[str] = None
    sub_category: Optional[str] = None
    brand: Optional[str] = None
    vendor: Optional[str] = None
    specs: Optional[dict] = None
    description: Optional[str] = None
    scenario: Optional[str] = None
    features: Optional[List[str]] = None
    certification: Optional[str] = None
    status: Optional[ProductStatus] = None
    tags: Optional[List[str]] = None


class ProductResponse(BaseModel):
    """产品响应"""
    id: str
    name: str
    model: Optional[str] = None
    category: Optional[str] = None
    sub_category: Optional[str] = None
    brand: Optional[str] = None
    vendor: Optional[str] = None
    specs: Optional[dict] = None
    description: Optional[str] = None
    scenario: Optional[str] = None
    features: Optional[List[str]] = None
    certification: Optional[str] = None
    status: str
    tags: Optional[List[str]] = None
    created_at: str
    updated_at: str


class ProductListResponse(BaseModel):
    """产品列表响应"""
    total: int
    page: int
    page_size: int
    items: List[ProductResponse]


class ProductPriceCreate(BaseModel):
    """创建产品报价请求"""
    price_type: str = Field(..., description="standard/discount/custom/cost")
    unit_price: float
    currency: str = "CNY"
    unit: str = "套"
    discount_rate: Optional[float] = None
    valid_from: str
    valid_to: Optional[str] = None
    customer_level: Optional[str] = None
    region: Optional[str] = None
    project_type: Optional[str] = None
    notes: Optional[str] = None


class ProductPriceResponse(BaseModel):
    """产品报价响应"""
    id: str
    product_id: str
    price_type: str
    unit_price: float
    currency: str
    unit: str
    discount_rate: Optional[float] = None
    valid_from: str
    valid_to: Optional[str] = None
    customer_level: Optional[str] = None
    is_active: bool
    created_at: str


# ============ Product Endpoints ============

@router.get("", response_model=ProductListResponse)
async def list_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取产品列表"""
    # 构建查询
    query = select(Product).where(Product.deleted_at.is_(None))
    
    if category:
        query = query.where(Product.category == category)
    
    if status:
        query = query.where(Product.status == status)
    
    if keyword:
        query = query.where(
            or_(
                Product.name.contains(keyword),
                Product.model.contains(keyword),
                Product.brand.contains(keyword),
            )
        )
    
    # 统计总数
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # 分页
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    products = result.scalars().all()
    
    return ProductListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[
            ProductResponse(
                id=str(p.id),
                name=p.name,
                model=p.model,
                category=p.category,
                sub_category=p.sub_category,
                brand=p.brand,
                vendor=p.vendor,
                specs=p.specs,
                description=p.description,
                scenario=p.scenario,
                features=p.features,
                certification=p.certification,
                status=get_enum_value(p.status),
                tags=p.tags,
                created_at=p.created_at.isoformat(),
                updated_at=p.updated_at.isoformat(),
            )
            for p in products
        ],
    )


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取产品详情"""
    result = await db.execute(
        select(Product)
        .options(selectinload(Product.prices))
        .where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="产品不存在",
        )
    
    return ProductResponse(
        id=str(product.id),
        name=product.name,
        model=product.model,
        category=product.category,
        sub_category=product.sub_category,
        brand=product.brand,
        vendor=product.vendor,
        specs=product.specs,
        description=product.description,
        scenario=product.scenario,
        features=product.features,
        certification=product.certification,
        status=get_enum_value(product.status),
        tags=product.tags,
        created_at=product.created_at.isoformat(),
        updated_at=product.updated_at.isoformat(),
    )


@router.post("", response_model=ProductResponse)
async def create_product(
    request: ProductCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建产品"""
    product = Product(
        name=request.name,
        model=request.model,
        category=request.category,
        sub_category=request.sub_category,
        brand=request.brand,
        vendor=request.vendor,
        specs=request.specs,
        description=request.description,
        scenario=request.scenario,
        features=request.features,
        certification=request.certification,
        tags=request.tags,
        status=ProductStatus.ACTIVE,
        created_by=current_user.id,
    )
    db.add(product)
    await db.commit()
    await db.refresh(product)
    
    logger.info(f"Product created by {current_user.username}: {product.name}")
    
    return ProductResponse(
        id=str(product.id),
        name=product.name,
        model=product.model,
        category=product.category,
        sub_category=product.sub_category,
        brand=product.brand,
        vendor=product.vendor,
        specs=product.specs,
        description=product.description,
        scenario=product.scenario,
        features=product.features,
        certification=product.certification,
        status=get_enum_value(product.status),
        tags=product.tags,
        created_at=product.created_at.isoformat(),
        updated_at=product.updated_at.isoformat(),
    )


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: UUID,
    request: ProductUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新产品"""
    result = await db.execute(
        select(Product).where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="产品不存在",
        )
    
    # 更新字段
    for field, value in request.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    
    await db.commit()
    await db.refresh(product)
    
    logger.info(f"Product updated by {current_user.username}: {product.name}")
    
    return ProductResponse(
        id=str(product.id),
        name=product.name,
        model=product.model,
        category=product.category,
        sub_category=product.sub_category,
        brand=product.brand,
        vendor=product.vendor,
        specs=product.specs,
        description=product.description,
        scenario=product.scenario,
        features=product.features,
        certification=product.certification,
        status=get_enum_value(product.status),
        tags=product.tags,
        created_at=product.created_at.isoformat(),
        updated_at=product.updated_at.isoformat(),
    )


@router.delete("/{product_id}")
async def delete_product(
    product_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除产品（软删除）"""
    # 检查权限
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足",
        )
    
    result = await db.execute(
        select(Product).where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="产品不存在",
        )
    
    # 软删除
    product.deleted_at = datetime.utcnow()
    product.status = ProductStatus.INACTIVE
    await db.commit()
    
    logger.info(f"Product deleted by {current_user.username}: {product.name}")
    
    return {"message": "产品已删除"}


# ============ Product Price Endpoints ============

@router.get("/{product_id}/prices")
async def list_product_prices(
    product_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取产品报价列表"""
    result = await db.execute(
        select(ProductPrice)
        .where(
            ProductPrice.product_id == product_id,
            ProductPrice.deleted_at.is_(None),
        )
        .order_by(ProductPrice.valid_from.desc())
    )
    prices = result.scalars().all()
    
    return [
        ProductPriceResponse(
            id=str(p.id),
            product_id=str(p.product_id),
            price_type=p.price_type,
            unit_price=p.unit_price,
            currency=p.currency,
            unit=p.unit,
            discount_rate=p.discount_rate,
            valid_from=p.valid_from,
            valid_to=p.valid_to,
            customer_level=p.customer_level,
            is_active=p.is_active,
            created_at=p.created_at.isoformat(),
        )
        for p in prices
    ]


@router.post("/{product_id}/prices")
async def create_product_price(
    product_id: UUID,
    request: ProductPriceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建产品报价"""
    # 检查产品是否存在
    result = await db.execute(
        select(Product).where(Product.id == product_id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="产品不存在",
        )
    
    price = ProductPrice(
        product_id=product_id,
        price_type=request.price_type,
        unit_price=request.unit_price,
        currency=request.currency,
        unit=request.unit,
        discount_rate=request.discount_rate,
        valid_from=request.valid_from,
        valid_to=request.valid_to,
        customer_level=request.customer_level,
        region=request.region,
        project_type=request.project_type,
        notes=request.notes,
        created_by=current_user.id,
    )
    db.add(price)
    await db.commit()
    await db.refresh(price)
    
    logger.info(f"Product price created for product {product_id}")
    
    return ProductPriceResponse(
        id=str(price.id),
        product_id=str(price.product_id),
        price_type=price.price_type,
        unit_price=price.unit_price,
        currency=price.currency,
        unit=price.unit,
        discount_rate=price.discount_rate,
        valid_from=price.valid_from,
        valid_to=price.valid_to,
        customer_level=price.customer_level,
        is_active=price.is_active,
        created_at=price.created_at.isoformat(),
    )