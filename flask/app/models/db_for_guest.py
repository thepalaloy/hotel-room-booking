from app import db
from flask_login import UserMixin
from sqlalchemy_serializer import SerializerMixin
from sqlalchemy import func, or_, and_
from datetime import datetime

# Room Model
class Room(db.Model, SerializerMixin):
    __tablename__ = 'rooms'
    id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(3))
    room_type_id = db.Column(db.Integer, db.ForeignKey('room_types.id'))
    check_in_date = db.Column(db.Date)
    check_out_date = db.Column(db.Date)
    is_available = db.Column(db.Boolean, default=True)

    def __init__(self, room_number, room_type_id, check_in_date=None, check_out_date=None):
        self.room_number = room_number
        self.room_type_id = room_type_id
        self.check_in_date = check_in_date
        self.check_out_date = check_out_date

    @classmethod
    def get_rooms_status(cls):
        return {room.room_number: room.is_available for room in cls.query.all()}

    @classmethod
    def update_availability(cls, session, room_id, new_availability):
        room = session.query(cls).filter_by(id=room_id).first()
        if room:
            room.is_available = new_availability
            session.commit()
            return True
        else:
            return False

    @classmethod
    def get_available_rooms(cls, check_in_date, check_out_date):
        available_rooms = db.session.query(
            cls.room_type_id,
            func.count(cls.id).label('count')
        ).filter(
            and_(
                cls.is_available == True,
                or_(
                    cls.check_in_date >= check_out_date,
                    cls.check_out_date <= check_in_date
                )
            )
        ).group_by(cls.room_type_id).all()

        room_types = {}
        for room_type_id, count in available_rooms:
            room_type = RoomType.query.get(room_type_id)
            room_types[room_type.name] = {
                'room_type_id': room_type_id,
                'available_count': count,
                'price': room_type.default_room_price,
                'discounted_price': room_type.default_room_price * (1 - room_type.discount_percentage / 100)
            }
        return room_types


# RoomType Model
class RoomType(db.Model, SerializerMixin):
    __tablename__ = 'room_types'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(15))
    default_room_price = db.Column(db.Float)
    discount_percentage = db.Column(db.Integer)
    desc = db.Column(db.String(250))

    def __init__(self, name, default_room_price, discount_percentage, desc):
        self.name = name
        self.default_room_price = default_room_price
        self.discount_percentage = discount_percentage
        self.desc = desc

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'default_room_price': self.default_room_price,
            'discount_percentage': self.discount_percentage,
            'desc': self.desc,
            'reduced_price': self.default_room_price * (1 - (self.discount_percentage / 100))
        }

    @classmethod
    def update_discount(cls, id, new_discount_percentage):
        room = cls.query.get(id)
        if room:
            room.discount_percentage = new_discount_percentage
            db.session.commit()
            return True
        else:
            return False

    @classmethod
    def get_all_room_types(cls):
        room_types = cls.query.all()
        room_types_data = {room_type: room_type.to_dict() for room_type in room_types}
        return room_types_data


# BookedRoomList Model
class BookedRoomList(db.Model, SerializerMixin):
    __tablename__ = 'booked_room_list'
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'))
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'))
    quantity = db.Column(db.Integer)

    def __init__(self, booking_id, room_id, quantity):
        self.booking_id = booking_id
        self.room_id = room_id
        self.quantity = quantity


# Booking Model
class Booking(db.Model, SerializerMixin):
    __tablename__ = 'bookings'
    id = db.Column(db.Integer, primary_key=True)
    guest_id = db.Column(db.Integer, db.ForeignKey('hotel_users.id'))
    check_in_date = db.Column(db.DateTime)
    check_out_date = db.Column(db.DateTime)
    num_guest = db.Column(db.Integer)
    total_booking_price = db.Column(db.Float)

    def __init__(self, guest_id, check_in_date, check_out_date, num_guest, total_booking_price):
        self.guest_id = guest_id
        self.check_in_date = check_in_date
        self.check_out_date = check_out_date
        self.num_guest = num_guest
        self.total_booking_price = total_booking_price

    @classmethod
    def get_guest_by_booking_number(cls, booking_number):
        return cls.query.filter_by(id=booking_number).first()


# HotelUser Model
class HotelUser(db.Model, SerializerMixin, UserMixin):
    __tablename__ = 'hotel_users'
    id = db.Column(db.Integer, primary_key=True)
    firstname = db.Column(db.String(50))
    lastname = db.Column(db.String(50))
    sex = db.Column(db.String(10))
    dob = db.Column(db.Date)
    phoneNo = db.Column(db.String(15))
    email = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(100))
    citizenID = db.Column(db.String(13))
    address = db.Column(db.String(200))
    postcode = db.Column(db.String(5))
    city = db.Column(db.String(30))
    country = db.Column(db.String(30))
    role = db.Column(db.String(30))

    def __init__(self, firstname, lastname, sex, dob, phoneNo, email, password, citizenID, address, postcode, city, country, role):
        self.firstname = firstname
        self.lastname = lastname
        self.sex = sex
        self.dob = dob
        self.phoneNo = phoneNo
        self.email = email
        self.password = password
        self.citizenID = citizenID
        self.address = address
        self.postcode = postcode
        self.city = city
        self.country = country
        self.role = role

    def get_role(self):
        return self.role

    @classmethod
    def search_by_booking_number(cls, booking_number):
        return cls.query.join(Booking).filter(Booking.id == booking_number).all()
