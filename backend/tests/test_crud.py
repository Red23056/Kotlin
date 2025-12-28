import pytest
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from crud import (
    create_user, get_user_by_username, create_event, 
    get_events, create_ticket, get_tickets_by_user, cancel_ticket
)
from schemas import UserCreate, EventCreate, TicketCreate

def test_create_and_get_event(db_session: Session):
    event_data = EventCreate(
        title="Test Concert",
        description="An amazing concert",
        date=datetime.utcnow() + timedelta(days=7),
        location="Concert Hall",
        total_tickets=100,
        price=50.0,
        category="Music"
    )
    
    event = create_event(db_session, event_data)
    
    assert event.title == "Test Concert"
    assert event.description == "An amazing concert"
    assert event.total_tickets == 100
    assert event.available_tickets == 100
    assert event.price == 50.0
    assert event.category == "Music"
    
    events = get_events(db_session)
    assert len(events) == 1
    assert events[0].title == "Test Concert"

def test_create_ticket(db_session: Session):
    user_data = UserCreate(
        email="ticket@example.com",
        username="ticketuser",
        full_name="Ticket User",
        password="testpass"
    )
    user = create_user(db_session, user_data)
    
    event_data = EventCreate(
        title="Test Event",
        description="Test",
        date=datetime.utcnow() + timedelta(days=1),
        location="Test",
        total_tickets=10,
        price=20.0
    )
    event = create_event(db_session, event_data)
    
    ticket_data = TicketCreate(event_id=event.id, quantity=2)
    ticket = create_ticket(db_session, ticket_data, user_id=user.id)
    
    assert ticket is not None
    assert ticket.user_id == user.id
    assert ticket.event_id == event.id
    assert ticket.quantity == 2
    assert ticket.total_price == 40.0
    assert ticket.status == "active"
    assert ticket.ticket_code is not None
    
    db_session.refresh(event)
    assert event.available_tickets == 8

def test_ticket_insufficient_tickets(db_session: Session):
    user_data = UserCreate(
        email="insufficient@example.com",
        username="insufficient",
        full_name="Test",
        password="test"
    )
    user = create_user(db_session, user_data)
    
    event_data = EventCreate(
        title="Limited Event",
        description="Test",
        date=datetime.utcnow() + timedelta(days=1),
        location="Test",
        total_tickets=1,
        price=10.0
    )
    event = create_event(db_session, event_data)
    
    ticket_data = TicketCreate(event_id=event.id, quantity=2)
    ticket = create_ticket(db_session, ticket_data, user_id=user.id)
    
    assert ticket is None

def test_cancel_ticket(db_session: Session):
    user_data = UserCreate(
        email="cancel@example.com",
        username="canceluser",
        full_name="Cancel User",
        password="test"
    )
    user = create_user(db_session, user_data)
    
    event_data = EventCreate(
        title="Cancel Event",
        description="Test",
        date=datetime.utcnow() + timedelta(days=1),
        location="Test",
        total_tickets=10,
        price=15.0
    )
    event = create_event(db_session, event_data)
    
    ticket_data = TicketCreate(event_id=event.id, quantity=3)
    ticket = create_ticket(db_session, ticket_data, user_id=user.id)
    
    initial_available = event.available_tickets
    
    cancelled = cancel_ticket(db_session, ticket.id, user.id)
    
    assert cancelled is not None
    assert cancelled.status == "cancelled"
    
    db_session.refresh(event)
    assert event.available_tickets == initial_available + 3

def test_search_events(db_session: Session):
    events_data = [
        EventCreate(
            title="Rock Concert",
            description="Awesome rock music",
            date=datetime.utcnow() + timedelta(days=5),
            location="Music Hall",
            total_tickets=100,
            price=60.0,
            category="Music"
        ),
        EventCreate(
            title="Jazz Night",
            description="Smooth jazz evening",
            date=datetime.utcnow() + timedelta(days=3),
            location="Jazz Club",
            total_tickets=50,
            price=40.0,
            category="Music"
        ),
        EventCreate(
            title="Tech Conference",
            description="Latest tech trends",
            date=datetime.utcnow() + timedelta(days=10),
            location="Convention Center",
            total_tickets=200,
            price=100.0,
            category="Technology"
        )
    ]
    
    for event_data in events_data:
        create_event(db_session, event_data)
    
    music_events = get_events(db_session, search="music")
    assert len(music_events) == 2
    
    jazz_events = get_events(db_session, search="jazz")
    assert len(jazz_events) == 1
    assert jazz_events[0].title == "Jazz Night"
    
    tech_events = get_events(db_session, search="tech")
    assert len(tech_events) == 1
    assert tech_events[0].title == "Tech Conference"