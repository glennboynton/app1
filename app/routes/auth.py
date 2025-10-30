#!/usr/bin/env python3
"""
Authentication Routes Module

Handles user authentication including login, logout, and registration. Implements
secure session management, password verification, and session timeout tracking.

Routes:
    GET/POST /login - User login
    GET /logout - User logout and session cleanup
    GET/POST /register - New user registration

Author: Glenn Boynton vibe coded using Perplexity AI Workspace
Modified: October 29, 2025
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, current_user
from app import db
from app.models.user import User
from app.forms.auth_forms import LoginForm, RegistrationForm
from datetime import datetime

# Create authentication blueprint
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


# --------------------

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    User login route.

    Displays login form and processes authentication. Supports login with
    username or email. Updates last_login timestamp and initializes session
    activity tracking on successful authentication.

    Methods:
        GET: Display login form
        POST: Process login credentials

    Returns:
        Response: Rendered login template or redirect to dashboard

    Template: templates/auth/login.html
    """
    # Redirect if already logged in
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    form = LoginForm()

    if form.validate_on_submit():
        # Support login with username or email
        user = User.query.filter(
            (User.username == form.username.data) | (User.email == form.username.data)
        ).first()

        # Verify user exists and password is correct
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            user.update_last_login()

            # Initialize session activity tracking
            session['last_activity'] = datetime.utcnow().isoformat()

            flash('Login successful!', 'success')

            # Redirect to next page if specified, otherwise dashboard
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.dashboard'))
        else:
            flash('Invalid username/email or password.', 'danger')

    return render_template('auth/login.html', form=form)


# --------------------

@auth_bp.route('/logout')
def logout():
    """
    User logout route.

    Logs out current user and clears session data. Provides secure session
    cleanup including activity tracking and authentication tokens.

    Methods:
        GET: Process logout and redirect

    Returns:
        Response: Redirect to login page
    """
    logout_user()
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


# --------------------

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    User registration route.

    Displays registration form and creates new user accounts. Validates
    username/email uniqueness and password requirements. Automatically
    hashes password with salt before storage.

    Methods:
        GET: Display registration form
        POST: Process new user registration

    Returns:
        Response: Rendered registration template or redirect to login

    Template: templates/auth/register.html
    """
    # Redirect if already logged in
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    form = RegistrationForm()

    if form.validate_on_submit():
        # Create new user instance
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)

        # Save to database
        db.session.add(user)
        db.session.commit()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html', form=form)
