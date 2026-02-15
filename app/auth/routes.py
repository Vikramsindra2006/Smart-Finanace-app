"""
Routes for Authentication Blueprint
Handles user registration, login, logout
"""

from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from urllib.parse import urlparse

from app.auth import bp
from app.auth.forms import RegistrationForm, LoginForm
from app.extensions import db
from app.models import User
from app.utils import validate_password_strength, create_default_categories


@bp.route('/register', methods=['GET', 'POST'])
def register():
    """Handle user registration"""
    
    # Redirect if user is already logged in
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = RegistrationForm()
    
    if form.validate_on_submit():
        # Additional password strength validation
        is_valid, message = validate_password_strength(form.password.data)
        if not is_valid:
            flash(message, 'danger')
            return render_template('register.html', form=form, title='Register')
        
        # Create new user
        user = User(
            username=form.username.data,
            email=form.email.data
        )
        user.set_password(form.password.data)
        
        # Save to database
        db.session.add(user)
        db.session.commit()
        
        # Create default categories for the user
        create_default_categories(user)
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('register.html', form=form, title='Register')


@bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login"""
    
    # Redirect if user is already logged in
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        # Find user by email
        user = User.query.filter_by(email=form.email.data).first()
        
        # Check if user exists and password is correct
        if user is None or not user.check_password(form.password.data):
            flash('Invalid email or password.', 'danger')
            return redirect(url_for('auth.login'))
        
        # Log the user in
        login_user(user, remember=True)
        
        # Get the next page from query parameters
        next_page = request.args.get('next')
        
        # Security check: ensure next_page is a relative URL
        if next_page and urlparse(next_page).netloc == '':
            return redirect(next_page)
        
        flash(f'Welcome back, {user.username}!', 'success')
        return redirect(url_for('main.dashboard'))
    
    return render_template('login.html', form=form, title='Login')


@bp.route('/logout')
def logout():
    """Handle user logout"""
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('auth.login'))