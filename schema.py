from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr
from models import TicketStatus


# --- USERS ---
class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str


# --- CATEGORIES ---
class CategoryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None

    class Config:
        from_attributes = True


# --- TICKET MESSAGES ---
class MessageCreate(BaseModel):
    sender_id: int
    message: str


class MessageResponse(BaseModel):
    id: int
    ticket_id: int
    sender_id: int
    message: str
    created_at: datetime

    class Config:
        from_attributes = True


# --- TICKETS ---
class TicketCreate(BaseModel):
    user_id: int
    category_id: int
    subject: str
    description: str


class TicketStatusUpdate(BaseModel):
    status: TicketStatus


class TicketResponse(BaseModel):
    id: int
    user_id: int
    category_id: int
    subject: str
    description: str
    status: TicketStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TicketDetailResponse(BaseModel):
    ticket: TicketResponse
    messages: List[MessageResponse]
