from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List

class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class User(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    date: datetime
    location: str
    total_tickets: int
    price: float
    category: Optional[str] = None

class EventCreate(EventBase):
    pass

class Event(EventBase):
    id: int
    available_tickets: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class TicketBase(BaseModel):
    event_id: int
    quantity: int

class TicketCreate(TicketBase):
    pass

class Ticket(TicketBase):
    id: int
    user_id: int
    total_price: float
    status: str
    purchase_date: datetime
    ticket_code: str
    
    class Config:
        from_attributes = True

class TicketWithEvent(Ticket):
    event: Event

class TicketWithUser(Ticket):
    user: User