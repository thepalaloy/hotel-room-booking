from flask_wtf import FlaskForm
from wtforms import (StringField, TextAreaField, IntegerField, BooleanField,
                     RadioField, EmailField, PasswordField)
from wtforms.validators import InputRequired, Length, Email, EqualTo, Regexp


from wtforms import StringField, PasswordField, BooleanField, SubmitField, IntegerField, SelectField, DateField, SelectMultipleField, widgets
from wtforms.validators import ValidationError, DataRequired, Email, EqualTo
from flask_login import current_user
from app.models import *
import datetime


# class CourseForm(FlaskForm):
#      title = StringField('Title', validators=[InputRequired(),
#                                               Length(min=10, max=100)])
#      description = TextAreaField('Course Description',
#                                  validators=[InputRequired(),
#                                              Length(max=200)])
#      price = IntegerField('Price', validators=[InputRequired()])
#      level = RadioField('Level',
#                         choices=['Beginner', 'Intermediate', 'Advanced'],
#                         validators=[InputRequired()])
#      available = BooleanField('Available', default='checked')


# class RegistrationForm(FlaskForm):
#     username = StringField('Username', validators=[InputRequired(),
#                                                    Length(min=2, max=20)])
#     email = EmailField('Email', validators=[InputRequired(), 
#                                             Email(message='Invalid Email')])
#     password = PasswordField('Password', validators=[InputRequired(), 
#                                                     Regexp('\d+', message='Password must contain at least one number')])
#     confirm_password = PasswordField('Confirm Password', 
#                                      validators=[InputRequired(), 
#                                                 EqualTo('password', message='Passwords must match')])

# ---------------------------------------------------------------------------------

class SignupForm(FlaskForm):
    firstname = StringField('Firstname', render_kw={"placeholder": "Enter firstname"}, validators=[InputRequired()])

    lastname = StringField('Lastname', render_kw={"placeholder": "Enter lastname"}, validators=[InputRequired()])

    email = EmailField('Email', render_kw={"placeholder": "Enter email address"}, validators=[InputRequired(), 
                                            Email(message='Invalid Email')])
    
    phoneNo = StringField('Phone number', render_kw={"placeholder": "Enter phone number"}, 
                      validators=[InputRequired(message='Phone number is required'),
                                    Length(min=10, max=15, message="Length doesn't match"),
                                    Regexp('^[0-9]+$', message='Phone number must contain only digits')])
    
    password = PasswordField('Password', render_kw={"placeholder": "Enter password"},
                            validators=[InputRequired(),
                                        Regexp('\d+', message='Password must contain at least one number')])
    
    cfpassword = PasswordField('Confirm Password', render_kw={"placeholder": "Confirm your password"}, 
                              validators=[InputRequired(), EqualTo('password', message="Password must match")])
    
    citizenID = StringField('Citizen ID', render_kw={"placeholder": "Enter citizen ID"}, validators=[InputRequired(),
        Regexp('^[0-9]+$', message='Citizen ID must contain only digits')])
    
    dob = DateField('Birth Date' ,validators=[InputRequired()])

    sex = RadioField('Gender',
                        choices=['Male','Female', 'Prefer not to say'],
                        validators=[InputRequired()])
    
    address = StringField('Address', render_kw={"placeholder": "Enter street address"}, validators=[InputRequired()])

    city = StringField('City', render_kw={"placeholder": "Enter your city"}, validators=[InputRequired()])

    country = StringField('Country', render_kw={"placeholder": "Enter your country"}, validators=[InputRequired()])

    postcode = StringField('Postcode', render_kw={"placeholder": "Enter postal code"}, validators=[InputRequired()])


class SigninForm(FlaskForm):
    email = EmailField('Email', render_kw={"placeholder": "Enter email address"}, validators=[InputRequired(), 
                                            Email(message='Invalid Email')])
    password = PasswordField('Password', render_kw={"placeholder": "Enter password"},
                            validators=[InputRequired(),
                                        Regexp('\d+', message='Password must contain at least one number')])