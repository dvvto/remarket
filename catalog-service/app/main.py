from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from contextlib import asynccontextmanager
from uuid import UUID
from datetime import timezone

from app.database import get_session, init_db, Product, ProductStatusEnum
from app.generated.models import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
    ProductStatus,
    ErrorResponse
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    yield
    # Shutdown


app = FastAPI(
    title="Product Catalog API",
    description="API для управления товарами в маркетплейсе",
    version="1.0.0",
    lifespan=lifespan
)


def db_product_to_response(db_product: Product) -> ProductResponse:
    """Convert database Product model to ProductResponse"""
    # Ensure datetimes have timezone info
    created_at = db_product.created_at
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    
    updated_at = db_product.updated_at
    if updated_at.tzinfo is None:
        updated_at = updated_at.replace(tzinfo=timezone.utc)
    
    return ProductResponse(
        id=UUID(db_product.id),
        name=db_product.name,
        description=db_product.description,
        price=db_product.price,
        stock=db_product.stock,
        category=db_product.category,
        status=ProductStatus(db_product.status.value),
        created_at=created_at,
        updated_at=updated_at
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/products", response_model=ProductResponse, status_code=201)
async def create_product(
    product: ProductCreate,
    session: AsyncSession = Depends(get_session)
):
    """Создание товара"""
    db_product = Product(
        name=product.name,
        description=product.description,
        price=product.price,
        stock=product.stock,
        category=product.category,
        status=ProductStatusEnum(product.status.value)
    )
    
    session.add(db_product)
    await session.commit()
    await session.refresh(db_product)
    
    return db_product_to_response(db_product)


@app.get("/products/{id}", response_model=ProductResponse)
async def get_product(
    id: str,
    session: AsyncSession = Depends(get_session)
):
    """Получение товара по ID"""
    result = await session.execute(
        select(Product).where(Product.id == id)
    )
    db_product = result.scalar_one_or_none()
    
    if db_product is None:
        raise HTTPException(
            status_code=404,
            detail={"error": "NOT_FOUND", "message": f"Product with id {id} not found"}
        )
    
    return db_product_to_response(db_product)


@app.get("/products", response_model=ProductListResponse)
async def list_products(
    page: int = Query(0, ge=0, description="Номер страницы (начиная с 0)"),
    size: int = Query(20, ge=1, le=100, description="Размер страницы"),
    status: Optional[ProductStatus] = Query(None, description="Фильтр по статусу товара"),
    category: Optional[str] = Query(None, description="Фильтр по категории (точное совпадение)"),
    session: AsyncSession = Depends(get_session)
):
    """Список товаров с пагинацией и фильтрацией"""
    
    # Build query with filters
    query = select(Product)
    
    if status is not None:
        query = query.where(Product.status == ProductStatusEnum(status.value))
    
    if category is not None:
        query = query.where(Product.category == category)
    
    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await session.execute(count_query)
    total_elements = total_result.scalar() or 0
    
    # Apply pagination
    query = query.offset(page * size).limit(size)
    
    # Execute query
    result = await session.execute(query)
    db_products = result.scalars().all()
    
    # Convert to response models
    items = [db_product_to_response(p) for p in db_products]
    
    return ProductListResponse(
        items=items,
        totalElements=total_elements,
        page=page,
        size=size
    )


@app.put("/products/{id}", response_model=ProductResponse)
async def update_product(
    id: str,
    product: ProductUpdate,
    session: AsyncSession = Depends(get_session)
):
    """Обновление товара"""
    result = await session.execute(
        select(Product).where(Product.id == id)
    )
    db_product = result.scalar_one_or_none()
    
    if db_product is None:
        raise HTTPException(
            status_code=404,
            detail={"error": "NOT_FOUND", "message": f"Product with id {id} not found"}
        )
    
    # Update fields
    db_product.name = product.name
    db_product.description = product.description
    db_product.price = product.price
    db_product.stock = product.stock
    db_product.category = product.category
    db_product.status = ProductStatusEnum(product.status.value)
    
    await session.commit()
    await session.refresh(db_product)
    
    return db_product_to_response(db_product)


@app.delete("/products/{id}", status_code=204)
async def delete_product(
    id: str,
    session: AsyncSession = Depends(get_session)
):
    """Мягкое удаление товара (перевод в статус ARCHIVED)"""
    result = await session.execute(
        select(Product).where(Product.id == id)
    )
    db_product = result.scalar_one_or_none()
    
    if db_product is None:
        raise HTTPException(
            status_code=404,
            detail={"error": "NOT_FOUND", "message": f"Product with id {id} not found"}
        )
    
    # Soft delete - set status to ARCHIVED
    db_product.status = ProductStatusEnum.ARCHIVED
    
    await session.commit()
    
    return None