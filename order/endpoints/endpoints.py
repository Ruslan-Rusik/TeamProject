from decimal import Decimal

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from config.database_config.config import get_db
from config.fastapi_config.fastapi_config import templates
from config.routes.routes import order_router
from database.order import Order, OrderItem as OrderItemModel
from database.product import Product
from database.user import Buyer
from order.schema.schema import OrderCresate, OrderResponce


@order_router.get("/", name="orders:all_orders")
async def get_orders(request: Request, session: AsyncSession = Depends(get_db)):
    res = await session.execute(
        select(Order).options(selectinload(Order.order_items))
    )
    orders = res.scalars().all()
    return templates.TemplateResponse(
        request,
        name="order_template/order.html",
        context={"orders": orders},
    )


@order_router.post(
    "/",
    response_model=OrderResponce,
    status_code=status.HTTP_201_CREATED,
)
async def create_order(
    order_data: OrderCresate,
    session: AsyncSession = Depends(get_db),
):
    try:
        res = await session.execute(
            select(Buyer).where(Buyer.id == order_data.buyer_id)
        )
        buyer = res.scalar_one_or_none()

        if buyer is None:
            raise HTTPException(
                status_code=404,
                detail="Buyer не найден",
            )

        new_order = Order(
            buyer_id=order_data.buyer_id,
            total_price=Decimal("0.00"),
        )

        session.add(new_order)
        await session.flush()

        total_price = Decimal("0.00")

        for item in order_data.items:
            res = await session.execute(
                select(Product).where(Product.id == item.product_id)
            )
            product = res.scalar_one_or_none()

            if product is None:
                raise HTTPException(
                    status_code=404,
                    detail="Product не найден",
                )

            if product.stock < item.count:
                raise HTTPException(
                    status_code=400,
                    detail="продуктов нет в стоке",
                )

            item_total = product.price * item.count
            total_price += item_total
            product.stock -= item.count

            order_item = OrderItemModel(
                order_id=new_order.id,
                product_id=product.id,
                count=item.count,
                price=product.price,
                total_price=item_total,
            )
            session.add(order_item)

        new_order.total_price = total_price

        await session.commit()

        res = await session.execute(
            select(Order)
            .options(selectinload(Order.order_items))
            .where(Order.id == new_order.id)
        )
        created_order = res.scalar_one()

        return created_order

    except Exception:
        await session.rollback()
        raise

@order_router.get("/{order_id}", response_model=OrderResponce)
async def get_order(order_id: int, session: AsyncSession = Depends(get_db)):
    res = await session.execute(
        select(Order)
        .options(selectinload(Order.order_items))
        .where(Order.id == order_id)
    )
    order = res.scalar_one_or_none()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order is not found",
        )

    return order


