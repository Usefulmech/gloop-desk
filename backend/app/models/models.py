from sqlalchemy import Column, DateTime, Enum, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    tickets = relationship(
        "Ticket",
        back_populates="creator",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    messages = relationship(
        "TicketMessage",
        back_populates="sender",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class TicketCategory(Base):
    __tablename__ = "ticket_categories"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), nullable=True)

    tickets = relationship("Ticket", back_populates="category")


class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (
        Index("idx_tickets_subject", "subject"),
        Index("idx_tickets_status", "status"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", name="fk_tickets_user", ondelete="CASCADE"),
        nullable=False,
    )
    category_id = Column(
        Integer,
        ForeignKey("ticket_categories.id", name="fk_tickets_category", ondelete="RESTRICT"),
        nullable=False,
    )
    subject = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(
        Enum("Open", "In Progress", "Resolved", name="ticket_status_enum"),
        server_default="Open",
        default="Open",
        nullable=False,
    )
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    creator = relationship("User", back_populates="tickets")
    category = relationship("TicketCategory", back_populates="tickets")
    messages = relationship(
        "TicketMessage",
        back_populates="ticket",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="TicketMessage.created_at",
    )

    @property
    def category_name(self) -> str:
        return self.category.name


class TicketMessage(Base):
    __tablename__ = "ticket_messages"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    ticket_id = Column(
        Integer,
        ForeignKey("tickets.id", name="fk_messages_ticket", ondelete="CASCADE"),
        nullable=False,
    )
    sender_id = Column(
        Integer,
        ForeignKey("users.id", name="fk_messages_sender", ondelete="CASCADE"),
        nullable=False,
    )
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    ticket = relationship("Ticket", back_populates="messages")
    sender = relationship("User", back_populates="messages")

    @property
    def author_name(self) -> str:
        return self.sender.full_name