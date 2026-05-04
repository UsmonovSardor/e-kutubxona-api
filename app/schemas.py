from pydantic import BaseModel, EmailStr
from datetime import datetime


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    balance: float

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class BookCreate(BaseModel):
    title: str
    author: str
    price: float
    genre: str
    available_copies: int


class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    price: float
    genre: str
    available_copies: int

    class Config:
        from_attributes = True


class TransactionResponse(BaseModel):
    id: int
    user_id: int
    book_id: int
    type: str
    created_at: datetime

    class Config:
        from_attributes = True