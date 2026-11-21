from datetime import datetime
from decimal import Decimal
from typing import List
from pydantic import BaseModel, Field


class OrderItemCreate(BaseModel):
    product_id: int
    count: int = Field(..., gt=0)


class OrderCresate(BaseModel):
    buyer_id: int
    items: List[OrderItemCreate]


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    count: int
    price: Decimal
    total_price: Decimal

    class Config:
        from_attributes = True


class OrderResponce(BaseModel):
    id: int
    buyer_id: int
    total_price: Decimal
    dt: datetime
    order_items: List[OrderItemResponse]

    class Config:
        from_attributes = True