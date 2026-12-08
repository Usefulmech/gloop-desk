"""Pydantic schema modules."""

from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from typing import Literal


class UserCreate(BaseModel):
    username: str = Field(min_length=6, max_length=16)
    email: EmailStr
    password: str = Field(min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr


class MessageCreate(BaseModel):
    ticket_id: int
    user_id: int
    description: str = Field(min_length=10, max_length=200)


class TicketCreate(BaseModel):
    subject: str = Field(min_length=5, max_length=50)
    description: str = Field(min_length=10, max_length=200)
    user_id: int
    category_id: int


class TicketResponse(BaseModel):
    id: int
    subject: str
    description: str
    status: str
    created_at: datetime


class MessageResponse(BaseModel):
    message: str
    message_id: int
    ticket_id: int


class TicketStatusUpdate(BaseModel):
    status: Literal["Open", "In Progress", "Resolved"]


class TicketMessageResponse(BaseModel):
    id: int
    ticket_id: int
    user_id: int
    description: str
    created_at: datetime
