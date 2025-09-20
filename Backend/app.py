from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
import uuid

from database import init_db, get_session
from models import User, Product, CartItem
from auth import hash_password, verify_password, create_access_token, decode_token
from mpesa import stk_push_simulate

from pydantic import BaseModel

app = FastAPI()

class RegisterIn(BaseModel):
    username: str
    email: str
    password: str

class LoginIn(BaseModel):
    username: str
    password: str

class AddToCartIn(BaseModel):
    product_id: int
    quantity: int = 1

class CheckoutIn(BaseModel):
    phone_number: str  # M-Pesa phone

@app.on_event("startup")
def on_startup():
    init_db()
    # seed products
    with Session(get_session().cr_frame.f_locals['session'].bind) as s:
        pass

# simplified dependency to get current user from header token 'Authorization: Bearer <token>'
from fastapi import Header

def get_current_user(authorization: str = Header(None), session: Session = Depends(get_session)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing auth header")
    token = authorization.split(' ')[1]
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = session.get(User, payload.get('sub'))
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

@app.post('/api/register')
def register(in_data: RegisterIn, session: Session = Depends(get_session)):
    user = User(username=in_data.username, email=in_data.email, hashed_password=hash_password(in_data.password))
    session.add(user)
    session.commit()
    session.refresh(user)
    token = create_access_token({"sub": user.id})
    return {"token": token, "user": {"id": user.id, "username": user.username, "email": user.email}}

@app.post('/api/login')
def login(in_data: LoginIn, session: Session = Depends(get_session)):
    statement = select(User).where(User.username == in_data.username)
    user = session.exec(statement).first()
    if not user or not verify_password(in_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail='Invalid credentials')
    token = create_access_token({"sub": user.id})
    return {"token": token}

@app.get('/api/products', response_model=List[Product])
def list_products(session: Session = Depends(get_session)):
    statement = select(Product)
    products = session.exec(statement).all()
    return products

@app.post('/api/cart')
def add_to_cart(item: AddToCartIn, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    cart_item = CartItem(user_id=current_user.id, product_id=item.product_id, quantity=item.quantity)
    session.add(cart_item)
    session.commit()
    session.refresh(cart_item)
    return {"ok": True, "item": cart_item}

@app.get('/api/cart')
def view_cart(current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    statement = select(CartItem).where(CartItem.user_id == current_user.id)
    items = session.exec(statement).all()
    return items

@app.post('/api/checkout')
async def checkout(data: CheckoutIn, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    # gather cart total
    statement = select(CartItem).where(CartItem.user_id == current_user.id)
    items = session.exec(statement).all()
    if not items:
        raise HTTPException(status_code=400, detail='Cart empty')
    total = 0
    for it in items:
        p = session.get(Product, it.product_id)
        total += p.price_cents * it.quantity
    reference = str(uuid.uuid4())
    # call M-Pesa (simulated here)
    result = await stk_push_simulate(data.phone_number, total, reference)
    # In production you'd store order, clear cart, etc.
    return {"status": "initiated", "detail": result}