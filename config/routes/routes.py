from fastapi import APIRouter

user_router = APIRouter(prefix='/users')
product_router = APIRouter(prefix='/products')
order_router = APIRouter(prefix='/orders')


user_router_render = APIRouter(prefix='/render_user')
product_router_render = APIRouter(prefix='/render_product')
order_router_render = APIRouter(prefix='/render_order')
