
from app.db import get_db
from app.models import Ticket, User, TicketMessage, TicketCategory
from app.schemas import TicketMessageResponse, UserResponse, TicketResponse, TicketCreate, TicketStatusUpdate, UserCreate, MessageResponse, MessageCreate, UserLogin

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from typing import List
app = FastAPI(title="GloopDesk Customer Support API")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)

@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}

# to get all tickets
@app.get("/tickets", response_model=List[TicketResponse])
def get_all_tickets(status: str = None, db: Session = Depends(get_db)):

    if status and status not in ["Open", "In Progress", "Resolved"]:
        raise HTTPException(status_code=400, detail="Invalid ticket status")

    query = db.query(Ticket)

    if status:
        query = query.filter(Ticket.status == status)

    return query.all()

@app.post("/users", response_model=UserResponse, status_code=201)
def create_user(new_user: UserCreate, db: Session = Depends(get_db)):
    created_user = new_user.model_dump()
    existing_user= db.query(User).filter(User.email == created_user["email"]).first()
    if existing_user:
        raise HTTPException(status_code=409, detail="A user with this email already exists")
    created_user["password_hash"] = hash_password(created_user.pop("password"))
    user_created = User(**created_user)

    db.add(user_created)
    db.commit()
    db.refresh(user_created)
    return user_created
    
    


@app.post("/tickets", response_model=TicketResponse, status_code=201)
def create_ticket(new_ticket: TicketCreate, db: Session = Depends(get_db)):
    ticket_created = Ticket(**new_ticket.model_dump())
    db.add(ticket_created)
    db.commit()
    db.refresh(ticket_created)
    return ticket_created

@app.post("/messages", response_model=MessageResponse, status_code=201)
def create_message(new_message: MessageCreate, db: Session = Depends(get_db)):

    message_data = new_message.model_dump()

    ticket = db.query(Ticket).filter(Ticket.id == message_data["ticket_id"]).first()

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    message_created = TicketMessage(**message_data)

    db.add(message_created)
    db.commit()
    db.refresh(message_created)

    return {
        "message": "Message added successfully",
        "message_id": message_created.id,
        "ticket_id": message_created.ticket_id
    }

@app.patch("/tickets/{ticket_id}/status", response_model=TicketResponse)
def update_ticket_status(ticket_id: int, status_data: TicketStatusUpdate, db: Session = Depends(get_db)):

    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    if status_data.status not in ["Open", "In Progress", "Resolved"]:
        raise HTTPException(status_code=400, detail="Invalid ticket status")

    ticket.status = status_data.status

    db.commit()
    db.refresh(ticket)

    return ticket

@app.get("/tickets/{ticket_id}/messages", response_model=List[TicketMessageResponse])
def get_ticket_messages(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return db.query(TicketMessage).filter(TicketMessage.ticket_id == ticket_id).all()

@app.post("/login")
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_data.email).first()

    if user is None or not verify_password(user_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return {
        "message": "Login successful",
        "user_id": user.id,
        "username": user.username
    }

@app.get("/categories")
def get_categories(db: Session = Depends(get_db)):
    return db.query(TicketCategory).all()


@app.delete("/messages/{message_id}")
def delete_message(message_id: int, db: Session = Depends(get_db)):
    message = db.query(TicketMessage).filter(TicketMessage.id == message_id).first()

    if message is None:
        raise HTTPException(status_code=404, detail="Message not found")

    db.delete(message)
    db.commit()

    return {"message": "Message deleted successfully"}

