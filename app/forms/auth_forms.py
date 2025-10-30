#!/usr/bin/env python3
"""
Authentication Forms Module

Defines WTForms for user authentication including login and registration.
Implements field validation, CSRF protection, and custom validators for
username/email uniqueness checks.

Usage:
    from app.forms.auth_forms import LoginForm, RegistrationForm
    form = LoginForm()
    if form.validate_on_submit():
        # Process login

Author: Glenn Boynton vibe coded using Perplexity AI Workspace
Modified: October 29, 2025
"""

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from app.models.user import User


class LoginForm(FlaskForm):
    """
    User login form.

    Provides fields for username/email and password authentication. Includes
    'remember me' checkbox for persistent sessions and CSRF protection.

    Fields:
        username: Username or email for login
        password: User password (masked input)
        remember_me: Keep user logged in across sessions
        submit: Form submission button
    """

    username = StringField('Username or Email', 
                          validators=[DataRequired(), Length(min=3, max=120)])
    password = PasswordField('Password', 
                            validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Log In')


# --------------------

class RegistrationForm(FlaskForm):
    """
    New user registration form.

    Collects username, email, and password for new account creation. Validates
    username/email uniqueness and password confirmation match.

    Fields:
        username: Unique username (3-80 characters)
        email: Valid email address (unique)
        password: Password with minimum length requirement
        password2: Password confirmation field
        submit: Form submission button
    """

    username = StringField('Username', 
                          validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', 
                       validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Password', 
                            validators=[DataRequired(), Length(min=8)])
    password2 = PasswordField('Confirm Password', 
                             validators=[DataRequired(), EqualTo('password', 
                             message='Passwords must match')])
    submit = SubmitField('Register')


    # --------------------

    def validate_username(self, username):
        """
        Custom validator to ensure username uniqueness.

        Queries database to check if username already exists. Raises
        ValidationError if username is taken.

        Args:
            username: Form field object containing username value

        Raises:
            ValidationError: If username already exists in database

        Called from: WTForms validation chain during form.validate()
        """
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already taken. Please choose a different one.')


    # --------------------

    def validate_email(self, email):
        """
        Custom validator to ensure email uniqueness.

        Queries database to check if email already exists. Raises
        ValidationError if email is already registered.

        Args:
            email: Form field object containing email value

        Raises:
            ValidationError: If email already exists in database

        Called from: WTForms validation chain during form.validate()
        """
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different one.')
