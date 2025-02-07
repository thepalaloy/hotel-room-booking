import pytest
from app import app, db
from flask import Flask
from app.models.db_for_guest import HotelUser

# Configure the app for testing
@pytest.fixture(scope='module')
def test_client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'  # Use an in-memory database
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['WTF_CSRF_ENABLED'] = False  # Disable CSRF for testing purposes

    # Create the database tables
    db.create_all()

    with app.test_client() as client:
        yield client

    db.session.remove()
    db.drop_all()

# Test the /db endpoint to check if the DB connection works
def test_db_connection(test_client):
    response = test_client.get('/db')
    assert b'db works.' in response.data

# Test the /signin route for successful login
def test_signin(test_client):
    # Create a user for testing
    user = HotelUser(email='test@example.com', password='password123', role='guest')
    db.session.add(user)
    db.session.commit()

    # Test the login page without any credentials
    response = test_client.get('/signin')
    assert b'Sign In' in response.data  # Check if the login page loads

    # Test the login POST method with correct credentials
    response = test_client.post('/signin', data={'email': 'test@example.com', 'password': 'password123'})
    assert response.status_code == 302  # Should redirect after successful login
    assert b'Redirecting' in response.data  # Check for redirection (indicates success)

# Test the /booking/available_rooms endpoint for room availability
def test_booking_available_rooms(test_client):
    # Create a room type and room for testing
    from app.models.db_for_guest import Room, RoomType

    room_type = RoomType(name='Deluxe Room', price=1000)
    db.session.add(room_type)
    db.session.commit()

    room = Room(room_type_id=room_type.id, is_available=True)
    db.session.add(room)
    db.session.commit()

    # Test the available rooms filter
    response = test_client.post('/booking/available_rooms', data={
        'check_in': '2025-02-10',
        'check_out': '2025-02-15',
        'numGuest': 2
    })
    
    assert response.status_code == 200
    assert b'room_type_id' in response.data  # Check if room type id is in the response

# Test the /order/success route for successful order placement
def test_order_success(test_client):
    from flask_login import login_user
    from app.models.db_for_guest import HotelUser

    # Create a user and log them in
    user = HotelUser(email='testuser@example.com', password='password123', role='guest')
    db.session.add(user)
    db.session.commit()
    login_user(user)

    # Test POST request to success route (this would require a booking session to be created)
    response = test_client.post('/order/success', data={
        'check_in': '2025-02-10',
        'check_out': '2025-02-15',
        'num_guest': 2,
        'total_price': 5000
    })
    assert response.status_code == 200
    assert b'Success' in response.data  # Check if the success message appears

# Test the /order/cancel route for successful cancellation
def test_order_cancel(test_client):
    response = test_client.get('/order/cancel')
    assert response.status_code == 200
    assert b'Cancel' in response.data  # Check if the cancellation page loads
