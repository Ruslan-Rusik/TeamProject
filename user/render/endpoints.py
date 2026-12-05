from fastapi import APIRouter, Depends, HTTPException, status, FastAPI,Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from database.user import User, Buyer, Seller
from config.database_config.config import get_db
from config.fastapi_config.fastapi_config import templates
from config.routes.routes import user_router_render


@user_router_render.get("/users_page",name="users:users_page")
async def get_users(request:Request,session: AsyncSession = Depends(get_db)):
    res = await session.execute(select(User))
    users = res.scalars().all()
    context = {"users":users}
    return templates.TemplateResponse(request=request,name="user_template/users.html",context=context)

@user_router_render.get("/profile/{user_id}",name="user:profile")
async def get_user(user_id:int,request:Request,session: AsyncSession = Depends(get_db)):
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="юзер не найден")
    context = {"request": request, "user": user}
    return templates.TemplateResponse(request=request,name="user_template/user.html", context=context)