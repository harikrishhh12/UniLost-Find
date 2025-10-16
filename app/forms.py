"""
WTForms for Campus Lost & Found Portal
"""
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, DateTimeField, PasswordField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from datetime import datetime
from app.models import User


class LoginForm(FlaskForm):
    """User login form"""
    
    email = StringField('Email', validators=[
        DataRequired(message='Email is required.'),
        Email(message='Please enter a valid email address.')
    ], render_kw={'placeholder': 'Enter your email address'})
    
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required.')
    ], render_kw={'placeholder': 'Enter your password'})
    
    submit = SubmitField('Sign In')


class RegistrationForm(FlaskForm):
    """User registration form"""
    
    name = StringField('Full Name', validators=[
        DataRequired(message='Name is required.'),
        Length(min=2, max=100, message='Name must be between 2 and 100 characters.')
    ], render_kw={'placeholder': 'Enter your full name'})
    
    email = StringField('Email', validators=[
        DataRequired(message='Email is required.'),
        Email(message='Please enter a valid email address.')
    ], render_kw={'placeholder': 'Enter your university email'})
    
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required.'),
        Length(min=6, message='Password must be at least 6 characters long.')
    ], render_kw={'placeholder': 'Create a password'})
    
    password2 = PasswordField('Confirm Password', validators=[
        DataRequired(message='Please confirm your password.'),
        EqualTo('password', message='Passwords must match.')
    ], render_kw={'placeholder': 'Confirm your password'})
    
    submit = SubmitField('Create Account')
    
    def validate_email(self, email):
        """Check if email already exists"""
        user = User.query.filter_by(email=email.data.lower()).first()
        if user:
            raise ValidationError('Email already registered. Please use a different email address.')


class LostItemForm(FlaskForm):
    """Form for reporting lost items"""
    
    name = StringField('Item Name', validators=[
        DataRequired(message='Item name is required.'),
        Length(min=2, max=200, message='Item name must be between 2 and 200 characters.')
    ], render_kw={'placeholder': 'e.g., Blue Backpack, iPhone 13, Textbook'})
    
    description = TextAreaField('Description', validators=[
        DataRequired(message='Description is required.'),
        Length(min=10, max=1000, message='Description must be between 10 and 1000 characters.')
    ], render_kw={
        'placeholder': 'Provide a detailed description including color, brand, size, distinguishing features, contents, etc.',
        'rows': 4
    })
    
    date_lost = DateTimeField('Date & Time Lost', validators=[
        DataRequired(message='Date lost is required.')
    ], format='%Y-%m-%dT%H:%M', default=datetime.now)
    
    location = StringField('Location Lost', validators=[
        DataRequired(message='Location is required.'),
        Length(min=2, max=200, message='Location must be between 2 and 200 characters.')
    ], render_kw={'placeholder': 'e.g., Library 2nd Floor, Student Center, Science Building Room 101'})
    
    image = FileField('Photo (Optional)', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Only image files are allowed!')
    ])
    
    submit = SubmitField('Report Lost Item')


class FoundItemForm(FlaskForm):
    """Form for reporting found items"""
    
    name = StringField('Item Name', validators=[
        DataRequired(message='Item name is required.'),
        Length(min=2, max=200, message='Item name must be between 2 and 200 characters.')
    ], render_kw={'placeholder': 'e.g., Blue Backpack, iPhone 13, Textbook'})
    
    description = TextAreaField('Description', validators=[
        DataRequired(message='Description is required.'),
        Length(min=10, max=1000, message='Description must be between 10 and 1000 characters.')
    ], render_kw={
        'placeholder': 'Provide a detailed description including color, brand, size, distinguishing features, contents, etc.',
        'rows': 4
    })
    
    date_found = DateTimeField('Date & Time Found', validators=[
        DataRequired(message='Date found is required.')
    ], format='%Y-%m-%dT%H:%M', default=datetime.now)
    
    location = StringField('Location Found', validators=[
        DataRequired(message='Location is required.'),
        Length(min=2, max=200, message='Location must be between 2 and 200 characters.')
    ], render_kw={'placeholder': 'e.g., Library Information Desk, Student Center Lost & Found, Campus Security'})
    
    image = FileField('Photo (Optional)', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Only image files are allowed!')
    ])
    
    submit = SubmitField('Report Found Item')


class UpdateItemStatusForm(FlaskForm):
    """Form for updating item status"""
    
    status = SelectField('Status', choices=[
        ('active', 'Still Missing'),
        ('found', 'Found/Recovered'),
        ('closed', 'No Longer Looking')
    ], validators=[DataRequired()])
    
    submit = SubmitField('Update Status')


class MatchActionForm(FlaskForm):
    """Form for match actions (confirm/reject)"""
    
    action = SelectField('Action', choices=[
        ('confirmed', 'Confirm Match'),
        ('rejected', 'Not a Match')
    ], validators=[DataRequired()])
    
    submit = SubmitField('Update Match')