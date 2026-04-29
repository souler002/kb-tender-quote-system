"""
标书管理API
"""

from typing import Optional, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from pydantic import BaseModel, Field
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.logging import logger
from app.models.user import User, UserRole
from app.models.tender import (
    TenderTask,
    TenderAnalysis,
    HistoricalTender,
    TenderStatus,
    TenderPriority,
    HistoricalTenderStatus,
)
from app.api.v1.deps import get_current_user
from app.api.v1.utils import get_enum_value

router = APIRouter()


# ============ Pydantic Models ============

class TenderTaskCreate(BaseModel):
    """创建应标任务请求"""
    tender_name: str = Field(..., min_length=1, max_length=300)
    tender_no: Optional[str] = None
    industry: Optional[str] = None
    project_type: Optional[str] = None
    estimated_amount: Optional[float] = None
    deadline: Optional[str] = None
    priority: str = "normal"


class TenderTaskUpdate(BaseModel):
    """更新应标任务请求"""
    tender_name: Optional[str] = None
    tender_no: Optional[str] = None
    industry: Optional[str] = None
    project_type: Optional[str] = None
    estimated_amount: Optional[float] = None
    deadline: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[TenderStatus] = None
    assigned_to: Optional[UUID] = None


class TenderTaskResponse(BaseModel):
    """应标任务响应"""
    id: str
    tender_name: str
    tender_no: Optional[str] = None
    industry: Optional[str] = None
    project_type: Optional[str] = None
    estimated_amount: Optional[float] = None
    deadline: Optional[str] = None
    status: str
    priority: str
    assigned_to: Optional[str] = None
    created_by: Optional[str] = None
    created_at: str
    updated_at: str


class TenderTaskListResponse(BaseModel):
    """应标任务列表响应"""
    total: int
    page: int
    page_size: int
    items: List[TenderTaskResponse]


class TenderAnalysisResponse(BaseModel):
    """标书解析结果响应"""
    id: str
    task_id: str
    project_overview: Optional[dict] = None
    technical_requirements: List[dict]
    business_requirements: List[dict]
    credential_requirements: List[dict]
    score_criteria: List[dict]
    compliance_check: Optional[dict] = None
    human_verified: bool
    created_at: str


class HistoricalTenderResponse(BaseModel):
    """历史标书响应"""
    id: str
    title: str
    tender_no: Optional[str] = None
    industry: Optional[str] = None
    project_type: Optional[str] = None
    amount_range: Optional[str] = None
    amount: Optional[float] = None
    customer_name: Optional[str] = None
    status: str
    tags: Optional[List[str]] = None
    summary: Optional[str] = None
    created_at: str


# ============ Tender Task Endpoints ============

@router.get("/tasks", response_model=TenderTaskListResponse)
async def list_tender_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assigned_to: Optional[UUID] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取应标任务列表"""
    query = select(TenderTask).where(TenderTask.deleted_at.is_(None))
    
    if status:
        query = query.where(TenderTask.status == status)
    if priority:
        query = query.where(TenderTask.priority == priority)
    if assigned_to:
        query = query.where(TenderTask.assigned_to == assigned_to)
    
    # 统计
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # 分页
    query = query.order_by(TenderTask.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    tasks = result.scalars().all()
    
    return TenderTaskListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[
            TenderTaskResponse(
                id=str(t.id),
                tender_name=t.tender_name,
                tender_no=t.tender_no,
                industry=t.industry,
                project_type=t.project_type,
                estimated_amount=t.estimated_amount,
                deadline=t.deadline,
                status=get_enum_value(t.status),
                priority=t.priority,
                assigned_to=str(t.assigned_to) if t.assigned_to else None,
                created_by=str(t.created_by) if t.created_by else None,
                created_at=t.created_at.isoformat(),
                updated_at=t.updated_at.isoformat(),
            )
            for t in tasks
        ],
    )


@router.post("/tasks", response_model=TenderTaskResponse)
async def create_tender_task(
    request: TenderTaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建应标任务"""
    task = TenderTask(
        tender_name=request.tender_name,
        tender_no=request.tender_no,
        industry=request.industry,
        project_type=request.project_type,
        estimated_amount=request.estimated_amount,
        deadline=request.deadline,
        priority=request.priority,
        status=TenderStatus.PENDING,
        created_by=current_user.id,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    logger.info(f"Tender task created by {current_user.username}: {task.tender_name}")
    
    return TenderTaskResponse(
        id=str(task.id),
        tender_name=task.tender_name,
        tender_no=task.tender_no,
        industry=task.industry,
        project_type=task.project_type,
        estimated_amount=task.estimated_amount,
        deadline=task.deadline,
        status=get_enum_value(task.status),
        priority=task.priority,
        assigned_to=str(task.assigned_to) if task.assigned_to else None,
        created_by=str(task.created_by) if task.created_by else None,
        created_at=task.created_at.isoformat(),
        updated_at=task.updated_at.isoformat(),
    )


@router.get("/tasks/{task_id}", response_model=TenderTaskResponse)
async def get_tender_task(
    task_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取应标任务详情"""
    result = await db.execute(
        select(TenderTask).where(TenderTask.id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在",
        )
    
    return TenderTaskResponse(
        id=str(task.id),
        tender_name=task.tender_name,
        tender_no=task.tender_no,
        industry=task.industry,
        project_type=task.project_type,
        estimated_amount=task.estimated_amount,
        deadline=task.deadline,
        status=get_enum_value(task.status),
        priority=task.priority,
        assigned_to=str(task.assigned_to) if task.assigned_to else None,
        created_by=str(task.created_by) if task.created_by else None,
        created_at=task.created_at.isoformat(),
        updated_at=task.updated_at.isoformat(),
    )


@router.put("/tasks/{task_id}")
async def update_tender_task(
    task_id: UUID,
    request: TenderTaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新应标任务"""
    result = await db.execute(
        select(TenderTask).where(TenderTask.id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在",
        )
    
    for field, value in request.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    
    await db.commit()
    
    return {"message": "任务已更新"}


@router.post("/tasks/{task_id}/analyze")
async def analyze_tender(
    task_id: UUID,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传招标文件并解析"""
    # 检查任务是否存在
    result = await db.execute(
        select(TenderTask).where(TenderTask.id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在",
        )
    
    # 更新任务状态
    task.status = TenderStatus.ANALYZING
    
    # TODO: 实现文件上传和AI解析逻辑
    # 这里需要实现:
    # 1. 文件上传到MinIO
    # 2. PDF/Word解析
    # 3. AI提取关键信息
    # 4. 创建TenderAnalysis记录
    
    await db.commit()
    
    return {
        "message": "文件上传成功，开始解析",
        "task_id": str(task_id),
        "status": "analyzing",
    }


# ============ Historical Tender Endpoints ============

@router.get("/history")
async def list_historical_tenders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    industry: Optional[str] = None,
    project_type: Optional[str] = None,
    keyword: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取历史标书列表"""
    query = select(HistoricalTender).where(HistoricalTender.deleted_at.is_(None))
    
    if industry:
        query = query.where(HistoricalTender.industry == industry)
    if project_type:
        query = query.where(HistoricalTender.project_type == project_type)
    if keyword:
        query = query.where(
            or_(
                HistoricalTender.title.contains(keyword),
                HistoricalTender.customer_name.contains(keyword),
            )
        )
    
    # 统计
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # 分页
    query = query.order_by(HistoricalTender.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    tenders = result.scalars().all()
    
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [
            HistoricalTenderResponse(
                id=str(t.id),
                title=t.title,
                tender_no=t.tender_no,
                industry=t.industry,
                project_type=t.project_type,
                amount_range=t.amount_range,
                amount=t.amount,
                customer_name=t.customer_name,
                status=get_enum_value(t.status),
                tags=t.tags,
                summary=t.summary,
                created_at=t.created_at.isoformat(),
            )
            for t in tenders
        ],
    }


@router.post("/history")
async def create_historical_tender(
    title: str,
    industry: Optional[str] = None,
    project_type: Optional[str] = None,
    status: HistoricalTenderStatus = HistoricalTenderStatus.PENDING,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传历史标书"""
    # TODO: 实现文件上传和历史标书创建
    return {"message": "历史标书创建成功"}