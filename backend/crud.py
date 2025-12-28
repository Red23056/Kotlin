from sqlalchemy.orm import Session
from sqlalchemy import or_
import models
import schemas
from auth import get_password_hash, verify_password
import uuid
from datetime import datetime

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password,
        full_name=user.full_name
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

def get_event(db: Session, event_id: int):
    return db.query(models.Event).filter(models.Event.id == event_id).first()

def get_events(db: Session, skip: int = 0, limit: int = 100, search: str = None):
    query = db.query(models.Event)
    if search:
        query = query.filter(
            or_(
                models.Event.title.ilike(f"%{search}%"),
                models.Event.description.ilike(f"%{search}%"),
                models.Event.location.ilike(f"%{search}%")
            )
        )
    return query.offset(skip).limit(limit).all()

def create_event(db: Session, event: schemas.EventCreate):
    db_event = models.Event(
        title=event.title,
        description=event.description,
        date=event.date,
        location=event.location,
        total_tickets=event.total_tickets,
        available_tickets=event.total_tickets,
        price=event.price,
        category=event.category
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

def update_event(db: Session, event_id: int, event_update: schemas.EventCreate):
    db_event = get_event(db, event_id)
    if db_event:
        for key, value in event_update.dict().items():
            if key == "total_tickets":
                ticket_diff = value - db_event.total_tickets
                setattr(db_event, "available_tickets", db_event.available_tickets + ticket_diff)
            setattr(db_event, key, value)
        db.commit()
        db.refresh(db_event)
    return db_event

def delete_event(db: Session, event_id: int):
    db_event = get_event(db, event_id)
    if db_event:
        db.delete(db_event)
        db.commit()
    return db_event

def get_ticket(db: Session, ticket_id: int):
    return db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()

def get_ticket_by_code(db: Session, ticket_code: str):
    return db.query(models.Ticket).filter(models.Ticket.ticket_code == ticket_code).first()

def get_tickets_by_user(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Ticket).filter(models.Ticket.user_id == user_id).offset(skip).limit(limit).all()

def create_ticket(db: Session, ticket: schemas.TicketCreate, user_id: int):
    event = get_event(db, ticket.event_id)
    if not event or event.available_tickets < ticket.quantity:
        return None
    
    total_price = event.price * ticket.quantity
    ticket_code = str(uuid.uuid4()).replace("-", "")[:12].upper()
    
    db_ticket = models.Ticket(
        user_id=user_id,
        event_id=ticket.event_id,
        quantity=ticket.quantity,
        total_price=total_price,
        ticket_code=ticket_code
    )
    
    event.available_tickets -= ticket.quantity
    
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket

def cancel_ticket(db: Session, ticket_id: int, user_id: int):
    db_ticket = get_ticket(db, ticket_id)
    if db_ticket and db_ticket.user_id == user_id and db_ticket.status == "active":
        db_ticket.status = "cancelled"
        
        event = get_event(db, db_ticket.event_id)
        if event:
            event.available_tickets += db_ticket.quantity
        
        db.commit()
        db.refresh(db_ticket)
    return db_ticket