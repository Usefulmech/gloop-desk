from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field

TicketStatus = Literal["Open", "In Progress", "Resolved"]

class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100, examples=["Amina Yusuf"])
    email: EmailStr = Field(..., examples=["amina.yusuf@example.com"])
    password: str = Field(..., min_length=6, max_length=128, examples=["StrongPass123"])


class UserLogin(BaseModel):
    email: EmailStr = Field(..., examples=["amina.yusuf@example.com"])
    password: str = Field(..., min_length=1, examples=["StrongPass123"])


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LoginResponse(BaseModel):
    message: str
    user: UserResponse


class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, examples=["Technical Support"])
    description: Optional[str] = Field(
        None, max_length=255, examples=["Bug reports, errors, and system troubleshooting"]
    )


class CategoryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)



class TicketMessageCreate(BaseModel):
    sender_id: int = Field(..., gt=0)
    message: str = Field(..., min_length=1, examples=["I checked the logs and attached the error details."])


class TicketMessageResponse(BaseModel):
    id: int
    ticket_id: int
    sender_id: int
    message: str
    created_at: datetime
    sender: Optional[UserResponse] = None

    model_config = ConfigDict(from_attributes=True)




class TicketCreate(BaseModel):
    user_id: int = Field(..., gt=0)
    category_id: int = Field(..., gt=0)
    subject: str = Field(..., min_length=3, max_length=200, examples=["Cannot download receipt"])
    description: str = Field(
        ...,
        min_length=5,
        examples=["Clicking the download button on the receipt page returns an error."],
    )


class TicketStatusUpdate(BaseModel):
    status: TicketStatus = Field(..., examples=["In Progress"])


class TicketResponse(BaseModel):
    id: int
    user_id: int
    category_id: int
    subject: str
    description: str
    status: TicketStatus
    created_at: datetime
    updated_at: datetime
    creator: Optional[UserResponse] = None
    category: Optional[CategoryResponse] = None

    model_config = ConfigDict(from_attributes=True)


class TicketDetailResponse(TicketResponse):
    messages: List[TicketMessageResponse] = []