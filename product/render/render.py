from fastapi import Request, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from config.database_config.config import get_db
from config.routes.routes import product_router_render
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from database.models import Product
from config.fastapi_config.fastapi_config import templates



@product_router_render.get('/', response_class=HTMLResponse, name="products:products_page")
async def products_page(request: Request, session: AsyncSession = Depends(get_db)):
    stmt = select(Product)

    result = await session.execute(stmt)

    products = result.scalars().all()

    return templates.TemplateResponse(
        request=request,
        name='product_template/products.html',
        context={
            'products': products
        }
    )

@product_router_render.get('/{idx}', response_class=HTMLResponse, name="products:product_page")
async def product_page(idx: int, request: Request, session: AsyncSession = Depends(get_db)):
    stmt = (
        select(Product)
        .where(Product.id == idx)
    )

    result = await session.execute(stmt)

    product = result.scalar_one_or_none()

    return templates.TemplateResponse(
        request=request,
        name='product_template/product.html',
        context={
            'product': product
        }
    )






















