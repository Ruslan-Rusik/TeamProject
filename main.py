from fastapi import FastAPI, Request, Form, Depends
from contextlib import asynccontextmanager
from config.routes.routes import user_router, product_router, order_router, order_router_render, user_router_render, product_router_render
from config.fastapi_config.fastapi_config import templates

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from config.database_config.config import get_db, engine, session, Base
from database.models import Seller, Product, Category, User
from sqlalchemy import select

import product.endpoints.endpoints, user.endpoints.endpoints, order.endpoints.endpoints
import user.render.endpoints, order.render.render


@asynccontextmanager
async def startup(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

app = FastAPI(lifespan=startup)
app.include_router(user_router)
app.include_router(product_router)
app.include_router(order_router)
app.include_router(user_router_render)
app.include_router(product_router_render)
app.include_router(order_router_render)

@app.get('/')
async def main(request: Request, db: AsyncSession = Depends(get_db)):
    product_result = await db.execute(select(Product.name, Product.description, Product.stock, Product.price,
                                             User.username.label('seller_name'), Category.name.label('category_name'))
                                      .join(Seller, Product.seller_id == Seller.id)
                                      .join(User, Seller.user_id == User.id)
                                      .join(Category, Product.category_id == Category.id)
                                      )
    products = product_result.all()
    return templates.TemplateResponse(request, name='main_page.html', context={'products': products})