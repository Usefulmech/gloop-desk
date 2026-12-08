from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from db import Base, sessionLocal, engine
from auth import hash_pwd, verify_pwd
from models import User, TicketCategory, Ticket, TicketMessage, TicketStatus
from schema import (UserResponse, UserCreate, TokenResponse, LoginRequest, 
                 CategoryResponse, TicketResponse, TicketCreate, TicketDetailResponse,
                 MessageResponse, TicketStatusUpdate, MessageCreate)

# --- DATABASE SETUP (Update with your MySQL credentials) ---
DATABASE_URL = "mysql+pymysql://root:your_password@localhost:3306/ticketing_db"

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Customer Support Ticketing System")

# Allow frontend HTML/JS to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


# 1a. User Registration
@app.post("/register", response_model= UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(
        full_name=user.full_name,
        email=user.email,
        password_hash=hash_pwd(user.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


# 1b. User Login
@app.post("/login", response_model= TokenResponse)
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user or not verify_pwd(credentials.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {
      "access_token": f"user_id_{user.id}",
      "token_type": "bearer"
    }


# Helper: Load Categories for Dropdown
@app.get("/categories", response_model=List[CategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    return db.query(TicketCategory).all()


# 2. Submit a Support Ticket
@app.post("/tickets", response_model= TicketResponse)
def create_ticket(ticket: TicketCreate, db: Session = Depends(get_db)):
    new_ticket = Ticket(
        user_id=ticket.user_id,
        category_id=ticket.category_id,
        subject=ticket.subject,
        description=ticket.description,
    )
    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)
    return new_ticket


# 3, 7, 8. View Submitted Tickets, Ticket History, & Search/Filter by Status
@app.get("/tickets", response_model=List[TicketResponse])
def get_tickets(
    user_id: Optional[int] = None,
    status: Optional[TicketStatus] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Ticket)

    if user_id:
        query = query.filter(Ticket.user_id == user_id)
    if status:
        query = query.filter(Ticket.status == status)
    if search:
        query = query.filter(Ticket.subject.ilike(f"%{search}%"))

    return query.order_by(Ticket.created_at.desc()).all()


# 4. View Details of a Single Ticket (plus its messages)
@app.get("/tickets/{ticket_id}", response_model=TicketDetailResponse)
def get_ticket_details(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    messages = (
        db.query(TicketMessage)
        .filter(TicketMessage.ticket_id == ticket_id)
        .order_by(TicketMessage.created_at.asc())
        .all()
    )
    return {"ticket": ticket, "messages": messages}


# 5. Add Messages / Follow-up Comments to a Ticket
@app.post("/tickets/{ticket_id}/messages", response_model=MessageResponse)
def add_message(ticket_id: int, msg: MessageCreate, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    new_msg = TicketMessage(
        ticket_id=ticket_id,
        sender_id=msg.sender_id,
        message=msg.message,
    )
    db.add(new_msg)
    db.commit()
    db.refresh(new_msg)
    return new_msg


# 6. Update a Ticket's Status (Open, In Progress, Resolved)
@app.patch("/tickets/{ticket_id}/status", response_model= TicketResponse)
def update_ticket_status(
    ticket_id: int, status_update: TicketStatusUpdate, db: Session = Depends(get_db)
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    ticket.status = status_update.status
    db.commit()
    db.refresh(ticket)
    return ticket
