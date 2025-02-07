import json
import secrets
import string
import stripe
import time
from flask import (jsonify, render_template,
                  request, url_for, flash, redirect, abort, session)

from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.urls import url_parse

from sqlalchemy.sql import text

from flask_login import login_user, login_required, logout_user, current_user

from app import app
from app import db
from app import login_manager
from app import oauth
from app.forms import forms
from app.models.db_for_guest import Room, Booking, BookedRoomList, HotelUser, RoomType
from datetime import datetime

import bcrypt


@login_manager.user_loader
def load_user(admin_id):
    # since the user_id is just the primary key of our
    # user table, use it in the query for the user
    return HotelUser.query.get(int(admin_id))


@app.route('/crash')
def crash():
    return 1/0


@app.route('/db')
def db_connection():
    try:
        with db.engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return '<h1>db works.</h1>'
    except Exception as e:
        return '<h1>db is broken.</h1>' + str(e)


# --------------------------------------- Authentication --------------------------------------------

@app.route('/google/')
def google():

    oauth.register(
        name='google',
        client_id=app.config['GOOGLE_CLIENT_ID'],
        client_secret=app.config['GOOGLE_CLIENT_SECRET'],
        server_metadata_url=app.config['GOOGLE_DISCOVERY_URL'],
        client_kwargs={
            'scope': 'openid email profile'
        }
    )

   # Redirect to google_auth function
    redirect_uri = url_for('google_auth', _external=True)
    return oauth.google.authorize_redirect(redirect_uri)


@app.route('/google/auth/')
def google_auth():
    token = oauth.google.authorize_access_token()
    app.logger.debug(str(token))

    userinfo = token['userinfo']
    app.logger.debug(" Google User " + str(userinfo))
    email = userinfo['email']
    phoneNo = ''
    sex = ''
    dob = datetime.now().strftime("%Y/%m/%d")
    citizenID = ''
    address = ''
    postcode = ''
    country = ''
    city = ''
    role = 'guest'
    user = HotelUser.query.filter_by(email=email).first()

    if not user:
        firstname = userinfo.get('given_name','')
        lastname = userinfo.get('family_name', '')
        random_pass_len = 8
        password = ''.join(secrets.choice(string.ascii_uppercase + string.digits)
                          for i in range(random_pass_len))
        #picture = userinfo['picture']
        new_user = HotelUser(email=email,password=generate_password_hash(password, method='sha256'),
                                firstname=firstname, lastname=lastname, phoneNo=phoneNo, sex=sex, dob=dob, citizenID=citizenID,
                                address=address, postcode=postcode, country=country, city=city, role=role)
        db.session.add(new_user)
        db.session.commit()
        user = HotelUser.query.filter_by(email=email).first()
    login_user(user)
    return redirect('/')


@app.route('/facebook')
def facebook():
    oauth.register(
        name="facebook",
        client_id = app.config['FACEBOOK_CLIENT_ID'],
        client_secret = app.config['FACEBOOK_CLIENT_SECRET'],
        authorize_url = 'https://www.facebook.com/dialog/oauth',
        authorize_params = None,
        access_token_url = 'https://graph.facebook.com/oauth/access_token',
        access_token_params = None,
        refresh_token_url = None,
        refresh_token_params = None,
        redirect_uri = "/facebook/auth/",
        client_kwargs = {"scope": "email"}
    )

    # Redirect to facebook_auth function
    redirect_uri = url_for("facebook_auth", _external=True)
    return oauth.facebook.authorize_redirect(redirect_uri)


@app.route('/facebook/auth/')
def facebook_auth():
    token = oauth.facebook.authorize_access_token()
    app.logger.debug(str(token))

    userinfo = oauth.facebook.get('https://graph.facebook.com/me?fields=id,name,email,picture').json()
    app.logger.debug(" Facebook User " + str(userinfo))
    email = userinfo["email"]
    phoneNo = ''
    sex = ''
    dob = datetime.now().strftime("%Y/%m/%d")
    citizenID = ''
    address = ''
    postcode = ''
    country = ''
    city = ''
    role = 'guest'
    user = HotelUser.query.filter_by(email=email).first()

    if not user:
        firstname = userinfo.get('given_name','')
        lastname = userinfo.get('family_name', '')
        random_pass_len = 8
        password = "".join(secrets.choice(string.ascii_uppercase + string.digits)
                          for i in range(random_pass_len))


        new_user = HotelUser(email=email,
                           password=generate_password_hash(
                                password, method="sha256"),
                           firstname=firstname, lastname=lastname, sex=sex,
                           dob=dob, phoneNo=phoneNo, citizenID=citizenID, address=address, postcode=postcode,
                           country=country, city=city, role=role)
                           
        db.session.add(new_user)
        db.session.commit()
        user = HotelUser.query.filter_by(email=email).first()
    login_user(user)
    return redirect("/")


@app.route('/signin' , methods=('GET', 'POST'))
def signin():
    form = forms.SigninForm()
    if request.method == 'POST' and form.validate_on_submit():
        
        # login code goes here
        email = request.form.get('email')
        password = request.form.get('password')
        remember = bool(request.form.get('remember'))

        user = HotelUser.query.filter_by(email=email).first()
         
        # check if the user actually exists
        # take the user-supplied password, hash it, and compare it to the
        # hashed password in the database
        if not user or not check_password_hash(user.password, password):
            flash('Please check your login details and try again.')
            # if the user doesn't exist or password is wrong, reload the page
            return redirect(url_for('signin'))
        
        login_user(user, remember=remember)

        if user.get_role() == 'admin':
            next_page = request.args.get('next')
            if not next_page or url_parse(next_page).netloc != '':
                next_page = url_for('room_manage')
            return redirect(next_page)

        elif user.get_role() == 'guest':
            next_page = request.args.get('next')
            if not next_page or url_parse(next_page).netloc != '':
                next_page = url_for('index')
            return redirect(next_page)
    return render_template('signin.html', form=form)


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    form = forms.SignupForm()
    if request.method == 'POST' and form.validate_on_submit():
        result = request.form.to_dict()
        app.logger.debug(str(result))

        validated = True
        validated_dict = {}
        valid_keys = ['firstname', 'lastname', 'email', 'phoneNo', 'password', 'citizenID', 'dob', 'sex', 'address', 'city', 'country', 'postcode']


        # validate the input
        for key in result:
            app.logger.debug(str(key)+": " + str(result[key]))
            # screen of unrelated inputs
            if key not in valid_keys:
                continue


            value = result[key].strip()
            if not value or value == 'undefined':
                validated = False
                break
            validated_dict[key] = value
            # code to validate and add user to database goes here
        app.logger.debug("validation done")
        if validated:
            app.logger.debug('validated dict: ' + str(validated_dict))
            firstname = validated_dict['firstname']
            lastname = validated_dict['lastname']
            email = validated_dict['email']
            phoneNo = validated_dict['phoneNo']
            password = validated_dict['password']
            citizenID = validated_dict['citizenID']
            dob = validated_dict['dob']
            sex = validated_dict['sex']
            address = validated_dict['address']
            city = validated_dict['city']
            country = validated_dict['country']
            postcode = validated_dict['postcode']

            role = 'guest'

            # if this returns a user, then the email already exists in database
            user = HotelUser.query.filter_by(email=validated_dict['email']).first()


            if user:
                # if a user is found, we want to redirect back to signup
                # page so user can try again
                flash('Email address already exists')
                return redirect(url_for('signin'))


            # create a new user with the form data. Hash the password so
            # the plaintext version isn't saved.
            app.logger.debug("preparing to add")
            new_user = HotelUser(firstname=firstname, lastname=lastname, email=email, phoneNo=phoneNo, password=generate_password_hash(
                                    password, method='sha256'), citizenID=citizenID, dob=dob, sex=sex, address=address, city=city, country=country, postcode=postcode, role=role)
            # add the new user to the database
            db.session.add(new_user)
            db.session.commit()

            return redirect(url_for('signin'))
    return render_template('signup.html', form=form)


@app.route('/logout')
# @login_required
def logout():
    logout_user()
    return redirect(url_for('signin'))

# --------------------------------------- Authentication ------------------------------------------
# ------------------------------------------- Admin------------------------------------------------

@app.route('/room_manage', methods=['GET', 'POST'])
@login_required
def room_manage():
    if request.method == 'POST':
        result = request.form.to_dict()
        app.logger.debug(str(result))

        validated = True
        validated_dict = dict()
        valid_keys = ['room_number', 'room_type_id', 'is_available']
    return render_template('room_management.html')

@app.route('/room_manage/checkin')
@login_required
def checkin():
    return render_template("checkin.html")

@app.route('/room_manage/checkout')
@login_required
def checkout():
    return render_template("checkout.html")


# ------------------------------------------- Admin------------------------------------------------
# ------------------------------------------ Booking-----------------------------------------------

# หน้าแรก
@app.route('/')
def index():
    return render_template("index.html")


# หน้า Booking
@app.route('/booking', methods=['GET', 'POST'])
def booking():
    room_types_list = RoomType.get_all_room_types()  # Get all room types for initial display (if needed)
    return render_template('booking.html', room_types_list=room_types_list)

# กรองห้องว่าง
@app.route("/booking/available_rooms", methods=['POST'])
def handle_form1_filter():
    form_data = request.form
    check_in = datetime.strptime(form_data["check_in"], "%Y-%m-%d")
    check_out = datetime.strptime(form_data["check_out"], "%Y-%m-%d")
    num_guest = int(form_data["numGuest"])
    num_nights = (check_out - check_in).days

    # Get available rooms based on check-in and check-out dates
    available_rooms = Room.get_available_rooms(check_in, check_out)

    # Prepare a response with room type details (price, discount, description, etc.)
    room_data = []
    for room_type_name, room_info in available_rooms.items():
        # Get the room type object from the database
        room_type = RoomType.query.filter_by(name=room_type_name).first()
        
        # Determine image based on room type
        image = room_type_name.replace(' ', '-') + '.jpg'
        
        room_data.append({
            'room_type_id': room_type.id,
            'room_type': room_type_name,
            'available_count': room_info['available_count'],
            'price': room_info['price'] * num_nights ,
            'discounted_price': room_info['discounted_price'] * num_nights ,
            'image': image,
            'description': room_type.desc
        })
    
    room_data.sort(key=lambda x: x['discounted_price'])

    return jsonify({'rooms': room_data})


# หน้ารวมราคาการจอง
@app.route('/booking/total', methods=['GET', 'POST'])
@login_required
def bookTotal():
    if request.method == 'POST':
        check_in = request.form['check_in']
        check_out = request.form['check_out']
        num_guest = request.form['num_guest']
        total_price = request.form['total_price']
        room_type_id = request.form['room_type_id']  # Retrieve room type ID

        # You can retrieve more room details from the database using room_type_id if necessary
        room_type = RoomType.query.filter_by(id=room_type_id).first()  # Fetch room type from database using ID

        if not room_type:
            flash('Room type not found, please try again', 'danger')
            return redirect(url_for('booking'))  # Redirect to booking page if room type is not found

        # Return the rendered page with booking details
        return render_template(
            'bookTotal.html', 
            room_type=room_type, 
            total_price=total_price, 
            check_in=check_in, 
            check_out=check_out, 
            num_guest=num_guest
        )

    # If GET request, just render the page without any booking details
    return render_template('bookTotal.html')


def generate_booking_id():
    # Use the current timestamp as part of the booking ID (in seconds)
    return str(int(time.time()))


# สร้างคำสั่งซื้อ
@app.route('/order/<booking_id>', methods=['POST'])
def order(booking_id):
    # if booking_id not in products:
    #     abort(404)
        
    room_type = RoomType.query.filter_by(id=booking_id).first()
    total_price = request.form['total_price']

    checkout_session = stripe.checkout.Session.create(
        line_items=[
            {
                'price_data': {
                    'product_data': {'name': room_type.name},
                    'unit_amount': total_price + "00",
                    'currency': 'thb',
                },
                'quantity': 1,
            },
        ],
        payment_method_types=['card'],
        mode='payment',
        success_url=request.host_url + 'order/success',
        cancel_url=request.host_url + 'order/cancel',
    )

    return redirect(checkout_session.url)


@app.route('/order/success', methods=['POST'])
@login_required
def success():
    # Retrieve the selected rooms from session
    selected_rooms = session.get('selected_rooms', [])
    if selected_rooms:
        booking_id = generate_booking_id()  # Generate a new booking ID

        # Store the booking details in the database
        booking = Booking(
            user_id=current_user.id,
            check_in_date=request.form['check_in'],
            check_out_date=request.form['check_out'],
            num_guest=request.form['num_guest'],
            total_booking_price=request.form['total_price']  # Make sure total price is passed correctly
        )
        db.session.add(booking)
        db.session.commit()

        # Store booked rooms in the BookedRoomList table
        for room_id, quantity in selected_rooms:
            new_booking_room = BookedRoomList(
                booking_id=booking.id,
                room_id=room_id,
                quantity=quantity
            )
            db.session.add(new_booking_room)

        db.session.commit()

        # Clear the session after booking
        session.pop('selected_rooms', None)

        return render_template('success.html')

    return redirect(url_for('bookTotal'))  # Redirect if no rooms were selected


# หน้าหลังยกเลิกการชำระเงิน
@app.route('/order/cancel')
@login_required
def cancel():
    return render_template('cancel.html')


# สินค้า (สำหรับการสั่งซื้อ)
products = {
    'standard': {
        'name': '1 Standard room(s), 2 Deluxe room(s)',
        'price': 40000,
    }
}

@app.route('/products')
@login_required
def buy_product():
    return render_template('products.html', products=products)


# ------------------------------------------ Booking-----------------------------------------------

