from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from config.database_config.config import get_db
from config.fastapi_config.fastapi_config import templates
from database.order import Order
from config.routes.routes import order_router, order_router_render



@order_router_render.get("/order_page", name="orders:order_page", response_class=HTMLResponse)
async def order_page(request: Request, session: AsyncSession = Depends(get_db)):
    res = await session.execute(
        select(Order)
        .options(selectinload(Order.order_items))
        .order_by(Order.id.desc())
    )
    orders = res.scalars().all()

    return templates.TemplateResponse(
        request,
        name="order_template/order.html",
        context={"orders": orders},
    )



@order_router_render.get("/order_page/{order_id}", name="orders:order_detail", response_class=HTMLResponse)
async def order_detail(
    order_id: int,
    request: Request,
    session: AsyncSession = Depends(get_db),
):
    res = await session.execute(
        select(Order)
        .where(Order.id == order_id)
        .options(selectinload(Order.order_items))
    )
    order = res.scalar_one_or_none()

    return templates.TemplateResponse(
        request,
        name="order_template/order_detail.html",
        context={"order": order, "order_id": order_id},
    )