from flask.cli import FlaskGroup
from werkzeug.security import generate_password_hash
from app import app, db
from app.models.db_for_guest import Room, RoomType, BookedRoomList, Booking, HotelUser
from datetime import datetime


cli = FlaskGroup(app)


@cli.command("create_db")
def create_db():
    db.drop_all()
    db.create_all()
    db.session.commit()


@cli.command("seed_db")
def seed_db():
    # seed room types
    standard_room = RoomType(name='Standard Room', default_room_price=1000, discount_percentage=10, desc='A room with a single bed')
    suite_room = RoomType(name='Suite Room', default_room_price=2000, discount_percentage=20, desc='A room with a double bed')
    deluxe_room = RoomType(name='Deluxe Room', default_room_price=3000, discount_percentage=30, desc='A room with a tripe bed')
    room_type_list = [standard_room, suite_room, deluxe_room]
    db.session.add_all(room_type_list)
    db.session.commit()
    
    # seed rooms
    for i in range(1,4):
        for j in range(1,11):
            db.session.add(Room(room_number=f"{i}{j:02d}", room_type_id=room_type_list[i-1].id, 
                           check_in_date=datetime(2022, 6, 30), check_out_date=datetime(2022, 7, 3)))
    db.session.commit()
    
    
    # seed guests
    guest1 = HotelUser(firstname="Jane", lastname="Smith", sex="female", dob=datetime(2003, 6, 30), 
                   phoneNo="0903456789", email="user0_test@gmail.com", 
                   password=generate_password_hash('1234', method='sha256'), citizenID="1579901234567", 
                   address="147/12 หมู่ 4 ต.A", city="เชียงใหม่", country="ไทย", postcode="50200", role="guest")
    db.session.add(guest1)
    db.session.commit()
    
    
    # seed booking
    booking1 = Booking(guest_id=guest1.id, check_in_date=datetime.now(), check_out_date=datetime.now(),
                       num_guest=5, total_booking_price=13000, )
    db.session.add(booking1)
    db.session.commit()
    
    
    # seed bookedRoomList
    association1 = BookedRoomList(booking_id=booking1.id, room_id=standard_room.id, quantity=1)
    association2 = BookedRoomList(booking_id=booking1.id, room_id=deluxe_room.id, quantity=2)
    db.session.add_all([association1, association2])
    db.session.commit()
    
    
    # seed Admin
    admin1 = HotelUser(firstname="Admin_firstname", lastname="Admin_lastname", sex="", dob=datetime(1999, 10, 7), 
                   phoneNo="", email="admin0.denim@gmail.com", 
                   password=generate_password_hash('12345', method='sha256'), citizenID="", 
                   address="", city="", country="", postcode="", role="admin")
    db.session.add(admin1)
    db.session.commit()



if __name__ == "__main__":
    cli()