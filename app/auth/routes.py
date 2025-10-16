"""
Authentication routes for Campus Lost & Found Portal
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from urllib.parse import urlparse
from app.auth import bp
from app.forms import LoginForm, RegistrationForm
from app.models import User
from app import db


@bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login route"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        # Find user by email
        user = User.query.filter_by(email=form.email.data.lower()).first()
        
        if user and user.check_password(form.password.data):
            # Log in the user
            login_user(user)
            flash(f'Welcome back, {user.name}!', 'success')
            
            # Redirect to intended page or dashboard
            next_page = request.args.get('next')
            if not next_page or urlparse(next_page).netloc != '':
                next_page = url_for('main.dashboard')
            return redirect(next_page)
        else:
            flash('Invalid email or password. Please try again.', 'danger')
    
    return render_template('auth/login.html', title='Sign In', form=form)


@bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration route"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        # Create new user
        user = User(
            name=form.name.data.strip(),
            email=form.email.data.lower().strip()
        )
        user.set_password(form.password.data)
        
        try:
            db.session.add(user)
            db.session.commit()
            
            flash(f'Account created successfully! Welcome to Campus Lost & Found, {user.name}!', 'success')
            
            # Log in the new user
            login_user(user)
            return redirect(url_for('main.dashboard'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while creating your account. Please try again.', 'danger')
    
    return render_template('auth/register.html', title='Create Account', form=form)


@bp.route('/logout')
def logout():
    """User logout route"""
    if current_user.is_authenticated:
        flash(f'Goodbye, {current_user.name}! You have been logged out successfully.', 'info')
    
    logout_user()
    return redirect(url_for('main.index'))