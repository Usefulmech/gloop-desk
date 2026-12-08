from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, joinedload, selectinload

from app.db.database import Base, engine, get_db
from app.models.models import Ticket, TicketCategory, TicketMessage, User
from app.schemas.schemas import (
    AuthResponse,
    CategoryCreate,
    CategoryResponse,
    TicketCreate,
    TicketEnvelope,
    TicketListResponse,
    TicketMessageCreate,
    TicketResponse,
    TicketStatus,
    TicketStatusUpdate,
    UserLogin,
    UserRegister,
)
from app.security.auth import hash_password, verify_password

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Customer Support Ticketing System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def ticket_query(db: Session):
    return db.query(Ticket).options(
        joinedload(Ticket.creator),
        joinedload(Ticket.category),
        selectinload(Ticket.messages).joinedload(TicketMessage.sender),
    )


def get_owned_ticket(db: Session, ticket_id: int, user_id: int) -> Ticket:
    ticket = (
        ticket_query(db)
        .filter(Ticket.id == ticket_id, Ticket.user_id == user_id)
        .first()
    )
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )
    return ticket


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


# Users: Registration & Login
@app.post(
    "/auth/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
)
@app.post(
    "/users/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
)
@app.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
)
def register_user(payload: UserRegister, db: Session = Depends(get_db)):
    normalized_email = payload.email.strip().lower()
    existing_user = db.query(User).filter(User.email == normalized_email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email address is already registered",
        )

    new_user = User(
        full_name=payload.full_name.strip(),
        email=normalized_email,
        password_hash=hash_password(payload.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return AuthResponse(user=new_user)


@app.post("/auth/login", response_model=AuthResponse)
@app.post("/users/login", response_model=AuthResponse, include_in_schema=False)
@app.post("/login", response_model=AuthResponse, include_in_schema=False)
def login_user(payload: UserLogin, db: Session = Depends(get_db)):
    normalized_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    return AuthResponse(user=user)


# Ticket categories
@app.get("/categories", response_model=List[CategoryResponse])
def list_categories(db: Session = Depends(get_db)):
    return db.query(TicketCategory).order_by(TicketCategory.name.asc()).all()


@app.post(
    "/categories",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)):
    category_name = payload.name.strip()
    existing = db.query(TicketCategory).filter(TicketCategory.name == category_name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category already exists",
        )

    category = TicketCategory(
        name=category_name,
        description=payload.description.strip() if payload.description else None,
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


# Tickets
@app.post("/tickets", response_model=TicketEnvelope, status_code=status.HTTP_201_CREATED)
def create_ticket(payload: TicketCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == payload.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    category_query = db.query(TicketCategory)
    if payload.category_id is not None:
        category = category_query.filter(TicketCategory.id == payload.category_id).first()
    else:
        category = category_query.filter(TicketCategory.name == payload.category.strip()).first()
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    ticket = Ticket(
        user_id=user.id,
        category_id=category.id,
        subject=payload.subject.strip(),
        description=payload.description.strip(),
        status="Open",
    )
    db.add(ticket)
    db.commit()
    ticket = ticket_query(db).filter(Ticket.id == ticket.id).first()
    return TicketEnvelope(ticket=ticket)


@app.get("/tickets", response_model=TicketListResponse)
def list_tickets(
    user_id: int = Query(gt=0),
    status_filter: Optional[TicketStatus] = Query(default=None, alias="status"),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = ticket_query(db).filter(Ticket.user_id == user_id)
    if status_filter:
        query = query.filter(Ticket.status == status_filter)
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        query = query.filter(
            (Ticket.subject.ilike(pattern)) | (Ticket.description.ilike(pattern))
        )

    tickets = query.order_by(Ticket.created_at.desc()).all()
    return TicketListResponse(tickets=tickets)


@app.get("/tickets/{ticket_id}", response_model=TicketEnvelope)
def get_ticket_detail(
    ticket_id: int,
    user_id: int = Query(gt=0),
    db: Session = Depends(get_db),
):
    return TicketEnvelope(ticket=get_owned_ticket(db, ticket_id, user_id))


@app.patch("/tickets/{ticket_id}", response_model=TicketEnvelope)
@app.patch(
    "/tickets/{ticket_id}/status",
    response_model=TicketEnvelope,
    include_in_schema=False,
)
def update_ticket_status(
    ticket_id: int,
    payload: TicketStatusUpdate,
    user_id: int = Query(gt=0),
    db: Session = Depends(get_db),
):
    ticket = get_owned_ticket(db, ticket_id, user_id)
    ticket.status = payload.status
    db.commit()
    return TicketEnvelope(ticket=get_owned_ticket(db, ticket_id, user_id))


@app.delete("/tickets/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")

    db.delete(ticket)
    db.commit()
    return None


@app.post(
    "/tickets/{ticket_id}/messages",
    response_model=TicketEnvelope,
    status_code=status.HTTP_201_CREATED,
)
def add_ticket_message(
    ticket_id: int,
    payload: TicketMessageCreate,
    db: Session = Depends(get_db),
):
    ticket = get_owned_ticket(db, ticket_id, payload.sender_id)
    sender = db.query(User).filter(User.id == payload.sender_id).first()
    if not sender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    db.add(
        TicketMessage(
            ticket_id=ticket.id,
            sender_id=sender.id,
            message=payload.message.strip(),
        )
    )
    db.commit()
    return TicketEnvelope(ticket=get_owned_ticket(db, ticket_id, sender.id))
