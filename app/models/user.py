#!/usr/bin/env python3
"""
User Model Module

Defines the User model for authentication and session management. Implements
password hashing with salt using Werkzeug security utilities, and integrates
with Flask-Login for user session management.

Usage:
    from app.models.user import User
    user = User(username='john', email='john@example.com')
    user.set_password('secure_password')
    db.session.add(user)
    db.session.commit()

Author: Glenn Boynton vibe coded using Perplexity AI Workspace
Modified: October 29, 2025
"""

from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


class User(UserMixin, db.Model):
    """
    User model for authentication and task ownership.

    Stores user credentials with hashed passwords (using pbkdf2:sha256 with
    automatic salting). Inherits from UserMixin to provide Flask-Login
    integration methods (is_authenticated, is_active, is_anonymous, get_id).

    Attributes:
        id (int): Primary key
        username (str): Unique username for login
        email (str): User's email address (unique)
        password_hash (str): Hashed password with salt
        created_at (datetime): Account creation timestamp
        last_login (datetime): Last successful login timestamp
        tasks (relationship): One-to-many relationship with Task model
    """

    __tablename__ = 'users'

    # Primary Key
    id = db.Column(db.Integer, primary_key=True)

    # Authentication Fields
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_login = db.Column(db.DateTime)

    # Relationships
    tasks = db.relationship('Task', backref='owner', lazy='dynamic', cascade='all, delete-orphan')


    # --------------------

    def set_password(self, password):
        """
        Hash and store user password with automatic salting.

        Uses Werkzeug's generate_password_hash with pbkdf2:sha256 algorithm.
        Salt is automatically generated and stored within the hash string.

        Args:
            password (str): Plain-text password to hash

        Returns:
            None

        Called from: User registration and password reset functions
        """
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)


    # --------------------

    def check_password(self, password):
        """
        Verify password against stored hash.

        Uses Werkzeug's check_password_hash which automatically extracts the
        salt from the stored hash and compares securely.

        Args:
            password (str): Plain-text password to verify

        Returns:
            bool: True if password matches, False otherwise

        Called from: Login authentication route
        """
        return check_password_hash(self.password_hash, password)


    # --------------------

    def update_last_login(self):
        """
        Update the last_login timestamp to current UTC time.

        Should be called after successful authentication to track user activity.

        Args:
            None

        Returns:
            None

        Called from: Login route after successful authentication
        """
        self.last_login = datetime.utcnow()
        db.session.commit()


    # --------------------

    def __repr__(self):
        """String representation of User instance."""
        return f'<User {self.username}>'
