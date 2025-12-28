let token = localStorage.getItem('token');
let currentUser = null;

document.addEventListener('DOMContentLoaded', function() {
    if (token) {
        checkAuth();
    }
    loadEvents();
});

async function checkAuth() {
    try {
        const response = await fetch('/users/me', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            currentUser = await response.json();
            updateUIForLoggedInUser();
        } else {
            logout();
        }
    } catch (error) {
        console.error('Auth check failed:', error);
    }
}

function updateUIForLoggedInUser() {
    document.getElementById('auth-buttons').style.display = 'none';
    document.getElementById('user-info').style.display = 'block';
    document.getElementById('username').textContent = `Welcome, ${currentUser.username}`;
    
    if (currentUser.is_admin) {
        document.getElementById('admin-tab').style.display = 'inline-block';
    }
    
    if (document.getElementById('my-tickets-tab').style.display !== 'none') {
        loadUserTickets();
    }
}

function showLogin() {
    document.getElementById('login-modal').style.display = 'block';
}

function showRegister() {
    document.getElementById('register-modal').style.display = 'block';
}

function showBuyTicket(event) {
    document.getElementById('event-title').textContent = event.title;
    document.getElementById('event-id').value = event.id;
    
    const details = `
        <p><i class="fas fa-calendar"></i> ${new Date(event.date).toLocaleString()}</p>
        <p><i class="fas fa-map-marker-alt"></i> ${event.location}</p>
        <p><i class="fas fa-ticket-alt"></i> Available: ${event.available_tickets}</p>
        <p><i class="fas fa-dollar-sign"></i> Price: $${event.price} each</p>
    `;
    document.getElementById('event-details').innerHTML = details;
    
    document.getElementById('ticket-modal').style.display = 'block';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

document.getElementById('login-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const formData = new FormData(this);
    const data = {
        username: formData.get('username'),
        password: formData.get('password')
    };
    
    try {
        const response = await fetch('/token', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams(data)
        });
        
        if (response.ok) {
            const result = await response.json();
            token = result.access_token;
            localStorage.setItem('token', token);
            closeModal('login-modal');
            await checkAuth();
        } else {
            alert('Login failed');
        }
    } catch (error) {
        console.error('Login error:', error);
    }
});

document.getElementById('register-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const formData = new FormData(this);
    const data = {
        username: formData.get('username'),
        email: formData.get('email'),
        full_name: formData.get('full_name'),
        password: formData.get('password')
    };
    
    try {
        const response = await fetch('/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            alert('Registration successful! Please login.');
            closeModal('register-modal');
            showLogin();
        } else {
            const error = await response.json();
            alert(`Registration failed: ${error.detail}`);
        }
    } catch (error) {
        console.error('Registration error:', error);
    }
});

function logout() {
    token = null;
    currentUser = null;
    localStorage.removeItem('token');
    document.getElementById('auth-buttons').style.display = 'block';
    document.getElementById('user-info').style.display = 'none';
    document.getElementById('admin-tab').style.display = 'none';
}

async function loadEvents(search = '') {
    try {
        const url = search ? `/events?search=${encodeURIComponent(search)}` : '/events';
        const response = await fetch(url);
        const events = await response.json();
        
        const eventsList = document.getElementById('events-list');
        eventsList.innerHTML = '';
        
        events.forEach(event => {
            const eventCard = document.createElement('div');
            eventCard.className = 'event-card';
            eventCard.innerHTML = `
                <h3>${event.title}</h3>
                <p>${event.description || 'No description'}</p>
                <div class="event-info">
                    <i class="fas fa-calendar"></i>
                    ${new Date(event.date).toLocaleString()}
                </div>
                <div class="event-info">
                    <i class="fas fa-map-marker-alt"></i>
                    ${event.location}
                </div>
                <div class="event-info tickets-info">
                    <i class="fas fa-ticket-alt"></i>
                    ${event.available_tickets} / ${event.total_tickets} tickets available
                </div>
                <div class="event-price">$${event.price}</div>
                ${event.category ? `<div class="event-info"><i class="fas fa-tag"></i> ${event.category}</div>` : ''}
                <button onclick="showBuyTicket(${JSON.stringify(event).replace(/"/g, '&quot;')})" 
                        ${event.available_tickets === 0 ? 'disabled style="opacity: 0.5;"' : ''}>
                    ${event.available_tickets === 0 ? 'Sold Out' : 'Buy Ticket'}
                </button>
            `;
            eventsList.appendChild(eventCard);
        });
    } catch (error) {
        console.error('Error loading events:', error);
    }
}

function searchEvents() {
    const searchInput = document.getElementById('search-input');
    loadEvents(searchInput.value);
}

document.getElementById('buy-ticket-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    if (!token) {
        alert('Please login first');
        return;
    }
    
    const quantity = document.getElementById('ticket-quantity').value;
    const eventId = document.getElementById('event-id').value;
    
    const data = {
        event_id: parseInt(eventId),
        quantity: parseInt(quantity)
    };
    
    try {
        const response = await fetch('/tickets', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            const ticket = await response.json();
            alert(`Ticket purchased successfully!\nTicket Code: ${ticket.ticket_code}`);
            closeModal('ticket-modal');
            loadEvents();
            loadUserTickets();
        } else {
            const error = await response.json();
            alert(`Purchase failed: ${error.detail}`);
        }
    } catch (error) {
        console.error('Purchase error:', error);
    }
});

async function loadUserTickets() {
    if (!token) return;
    
    try {
        const response = await fetch('/tickets/my', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const tickets = await response.json();
            const ticketsList = document.getElementById('tickets-list');
            ticketsList.innerHTML = '';
            
            if (tickets.length === 0) {
                ticketsList.innerHTML = '<p>You have no tickets yet.</p>';
                return;
            }
            
            tickets.forEach(async ticket => {
                const eventResponse = await fetch(`/events/${ticket.event_id}`);
                const event = await eventResponse.json();
                
                const ticketCard = document.createElement('div');
                ticketCard.className = 'ticket-card';
                ticketCard.innerHTML = `
                    <h3>${event.title}</h3>
                    <div class="event-info">
                        <i class="fas fa-calendar"></i>
                        ${new Date(event.date).toLocaleString()}
                    </div>
                    <div class="event-info">
                        <i class="fas fa-hashtag"></i>
                        Ticket Code: ${ticket.ticket_code}
                    </div>
                    <div class="event-info">
                        <i class="fas fa-ticket-alt"></i>
                        Quantity: ${ticket.quantity}
                    </div>
                    <div class="event-info">
                        <i class="fas fa-dollar-sign"></i>
                        Total: $${ticket.total_price}
                    </div>
                    <div class="event-info">
                        <i class="fas fa-info-circle"></i>
                        Status: ${ticket.status}
                    </div>
                    ${ticket.status === 'active' ? 
                        `<button onclick="cancelTicket(${ticket.id})">Cancel Ticket</button>` : 
                        ''
                    }
                `;
                ticketsList.appendChild(ticketCard);
            });
        }
    } catch (error) {
        console.error('Error loading tickets:', error);
    }
}

async function cancelTicket(ticketId) {
    if (!confirm('Are you sure you want to cancel this ticket?')) return;
    
    try {
        const response = await fetch(`/tickets/${ticketId}/cancel`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            alert('Ticket cancelled successfully');
            loadUserTickets();
            loadEvents();
        } else {
            const error = await response.json();
            alert(`Cancellation failed: ${error.detail}`);
        }
    } catch (error) {
        console.error('Cancellation error:', error);
    }
}

document.getElementById('create-event-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    if (!currentUser || !currentUser.is_admin) {
        alert('Admin access required');
        return;
    }
    
    const formData = new FormData(this);
    const data = {
        title: formData.get('title'),
        description: formData.get('description'),
        date: formData.get('date'),
        location: formData.get('location'),
        total_tickets: parseInt(formData.get('total_tickets')),
        price: parseFloat(formData.get('price')),
        category: formData.get('category') || null
    };
    
    try {
        const response = await fetch('/events', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            alert('Event created successfully');
            this.reset();
            loadEvents();
            showTab('events');
        } else {
            const error = await response.json();
            alert(`Event creation failed: ${error.detail}`);
        }
    } catch (error) {
        console.error('Event creation error:', error);
    }
});

function showTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.style.display = 'none';
    });
    
    document.querySelectorAll('.tab-button').forEach(button => {
        button.classList.remove('active');
    });
    
    document.getElementById(`${tabName}-tab`).style.display = 'block';
    
    event.target.classList.add('active');
    
    if (tabName === 'my-tickets' && token) {
        loadUserTickets();
    }
}

window.onclick = function(event) {
    if (event.target.classList.contains('modal')) {
        event.target.style.display = 'none';
    }
};