"""SQLAlchemy model modules."""

from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from app.db import Base

class User(Base):
    __tablename__ = "users"

    id  =               Column(Integer, primary_key=True, autoincrement=True)
    username =          Column(String(50), nullable=False, unique=True)
    email =             Column(String(255), nullable=False, unique=True)
    password_hash =     Column(String(255),nullable=False)
    created_at =        Column(TIMESTAMP, nullable=False, server_default=func.now())
    updated_at =        Column(TIMESTAMP, nullable=False, server_default=func.now(), onupdate=func.now())

class TicketCategory(Base):
    __tablename__ = "ticket_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category_name = Column(String(100), nullable=False, unique=True)

class Ticket(Base):
    __tablename__ = "tickets"
    id =            Column(Integer, primary_key=True,autoincrement=True)
    user_id =       Column(Integer, ForeignKey("users.id"), nullable=False)
    category_id =   Column(Integer, ForeignKey("ticket_categories.id"), nullable=False)
    subject =       Column(String(50), nullable=False)
    description =   Column(Text, nullable=False)
    status =        Column(String(50), nullable=False, server_default="Open")
    created_at =    Column(TIMESTAMP, nullable=False, server_default=func.now())
    updated_at =    Column(TIMESTAMP, nullable=False, server_default=func.now(), onupdate=func.now())

class TicketMessage(Base):
    __tablename__ = "ticket_messages"
    id =            Column(Integer, primary_key=True, autoincrement=True)
    ticket_id =     Column(Integer, ForeignKey("tickets.id"), nullable=False)
    user_id =       Column(Integer, ForeignKey("users.id"), nullable = False)
    description =   Column( Text, nullable=False)
    created_at =    Column(TIMESTAMP, nullable=False, server_default=func.now())