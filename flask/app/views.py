import json
import secrets
import string
import stripe
from flask import (jsonify, render_template,
                  request, url_for, flash, redirect, abort)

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

# ---------------------------------------------------------------------------------

@app.route('/')
def index():
    return render_template("index.html")

def calculate_total_price(formData_booking_AJAX, room_confirmed):
    check_in_date = formData_booking_AJAX["check-in"]
    check_out_date = formData_booking_AJAX["check-out"]
    night_count = (check_out_date - check_in_date).days
    
    booking_details = {
        "totalPrice" : 0.0,
        "Dates" : check_in_date.toDateString()+" - "+ check_out_date.toDateString(),
        "Reservation" : ["Standard, 2 room(s)", "Deluxe, 1 room(s)"],
        "night" : night_count
    }
    
    room_types_data = RoomType.get_all_room_types()
    
    for order in room_confirmed:
        booking_details['totalPrice'] += room_types_data[order]["reduced_price"]*night_count
        booking_details['Reservation'].append("{0}, {1} room(s)".format(order, room_confirmed[order]))
    
    return booking_details


@app.route('/booking', methods=['GET','POST'])
def booking():
    formData_booking_AJAX = []
    if request.method == 'POST':
        if 'form1_filter_submit' in request.form:
            result = request.form.to_dict()
            app.logger.debug("/booking " + str(result))
            validated = True
            validated_dict = dict()
            valid_keys = ["check-in", "check-out", "numGuest"]

            # validate the input
            for key in result:
                app.logger.debug(f"{key}: {result[key]}")
                
                # screen of unrelated inputs
                if key not in valid_keys:
                    continue

                value = result[key].strip()
                if not value or value == 'undefined':
                    validated = False
                    break
                validated_dict[key] = value
            
            if validated:
                formData_booking_AJAX = validated_dict
                return handle_form1_filter(request.form)
            
        elif 'form2_confirm_submit' in request.form:
            result = request.form.to_dict()
            app.logger.debug("/booking " + str(result))
            validated = True
            validated_dict = dict()
            valid_keys = ["check-in", "check-out", "numGuest"]

            # validate the input
            for key in result:
                app.logger.debug(f"{key}: {result[key]}")
                
                # screen of unrelated inputs
                if key not in valid_keys:
                    continue

                value = result[key].strip()
                if not value or value == 'undefined':
                    validated = False
                    break
                validated_dict[key] = value
            
            if validated:
                room_confirmed = request.form
                room_confirmed = list(filter(lambda x: x>0, room_confirmed))
                filtered_dict = {key: value for key, value in room_confirmed.items() if value > 0}
                url_params = '&'.join([f"{key}={value}" for key, value in filtered_dict.items()] +
                          [f"{key}={value}" for key, value in formData_booking_AJAX.items()])
                return redirect(url_for('booking/total', params=url_params))

    room_types_list = RoomType.get_all_room_types()
    return render_template('booking.html', room_types_list=room_types_list)



@app.route("/booking/available_rooms")
def handle_form1_filter(form_data):
    check_in = form_data["check-in"]
    check_out = form_data["check-out"]
    return jsonify([Room.available_rooms_by_dates(check_in, check_out)])


@app.route('/booking/total')
@login_required
def bookTotal():
    room_confirmed = {}
    formData_booking_AJAX = {}
    params = request.args
    for key in params:
        if key.startswith('key1'):
            room_confirmed[key] = params[key]
        elif key.startswith('key2'):
            formData_booking_AJAX[key] = params[key]
    
    booking_details = calculate_total_price(formData_booking_AJAX, room_confirmed)
    return render_template('bookTotal.html', booking_details=booking_details)


def bookedRoomList(booking_id, room_id, quantity): 
    new_booking = BookedRoomList(booking_id=booking_id, room_id=room_id, quantity=quantity)
    db.session.add(new_booking)
    db.session.commit()


@app.route('/signin' , methods=('GET', 'POST'))
def signin():
    form = forms.SigninForm()
    if request.method == 'POST' and form.validate_on_submit():
        # login code goes here
        email = request.form.get('email')
        password = request.form.get('password')
        #remember = bool(request.form.get('remember'))

        user = HotelUser.query.filter_by(email=email).first()
         
        # check if the user actually exists
        # take the user-supplied password, hash it, and compare it to the
        # hashed password in the database
        if not user or not check_password_hash(user.password, password):
            flash('Please check your login details and try again.')
            # if the user doesn't exist or password is wrong, reload the page
            return redirect(url_for('signin'))
        

        next_page = request.args.get('next')
        if not next_page or url_parse(next_page).netloc != '':
            next_page = url_for('/')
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
            new_user = HotelUser(**validated_dict, role=role)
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


products = {
        'standard': {
            'name': '1 Standard room(s), 2 Deluxe room(s)',
            'price': 40000,
        }
        # 'suite': {
        #     'name': 'suite',
        #     'price': 2000,
        # },
        # 'deluxe': {
        #     'name': 'deluxe',
        #     'price': 3000,
        # }
}


@app.route('/products')
@login_required
def buy_product():
    return render_template('products.html', products=products)


@app.route('/order/<product_id>', methods=['POST'])
def order(product_id):
    if product_id not in products:
        abort(404)

    checkout_session = stripe.checkout.Session.create(
        line_items=[
            {
                'price_data': {
                    'product_data': {
                        'name': products[product_id]['name'],
                    },
                    'unit_amount': products[product_id]['price'],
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


@app.route('/order/success')
@login_required
def success():
    return render_template('success.html')


@app.route('/order/cancel')
@login_required
def cancel():
    return render_template('cancel.html')
