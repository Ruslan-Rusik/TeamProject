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