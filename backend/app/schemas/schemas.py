from datetime import datetime
from typing import List, Literal, Optional

from pydantic import (
    AliasChoices,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    model_validator,
)

TicketStatus = Literal["Open", "In Progress", "Resolved"]


class UserRegister(BaseModel):
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        validation_alias=AliasChoices("name", "full_name"),
    )
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class UserResponse(BaseModel):
    id: int
    name: str = Field(validation_alias="full_name")
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class AuthResponse(BaseModel):
    user: UserResponse


class LoginResponse(AuthResponse):
    message: Optional[str] = None


class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=255)


class CategoryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class TicketMessageCreate(BaseModel):
    sender_id: int = Field(
        ...,
        gt=0,
        validation_alias=AliasChoices("user_id", "sender_id"),
    )
    message: str = Field(..., min_length=1)


class TicketMessageResponse(BaseModel):
    id: int
    ticket_id: int
    sender_id: int
    message: str
    author_name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TicketCreate(BaseModel):
    user_id: int = Field(..., gt=0)
    category: Optional[str] = Field(None, min_length=2, max_length=100)
    category_id: Optional[int] = Field(None, gt=0)
    subject: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=5)

    @model_validator(mode="after")
    def require_category(self) -> "TicketCreate":
        if self.category_id is None and not (self.category and self.category.strip()):
            raise ValueError("A category name or category_id is required")
        return self


class TicketStatusUpdate(BaseModel):
    status: TicketStatus


class TicketResponse(BaseModel):
    id: int
    user_id: int
    category_id: int
    category: str = Field(validation_alias="category_name")
    subject: str
    description: str
    status: TicketStatus
    created_at: datetime
    updated_at: datetime
    messages: List[TicketMessageResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class TicketEnvelope(BaseModel):
    ticket: TicketResponse


class TicketListResponse(BaseModel):
    tickets: List[TicketResponse]
