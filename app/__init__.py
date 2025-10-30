#!/usr/bin/env python3
"""
Flask Application Factory Module

This module implements the application factory pattern for Flask. It creates and
configures the Flask application instance, initializes extensions (SQLAlchemy,
Flask-Login, Flask-WTF, Flask-Scss), registers blueprints, and sets up security
middleware including session timeout management.

Usage:
    from app import create_app
    app = create_app('development')
    app.run()

Author: Glenn Boynton vibe coded using Perplexity AI Workspace
Modified: October 29, 2025
"""

from flask import Flask, session, g
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, current_user
from flask_scss import Scss
from datetime import datetime, timedelta
import os

# Initialize extensions (but don't bind to app yet)
db = SQLAlchemy()
login_manager = LoginManager()


# --------------------

def create_app(config_name='production'):
    """
    Application factory function.

    Creates and configures a Flask application instance with all necessary
    extensions, blueprints, and middleware.

    Args:
        config_name (str): Configuration environment to use ('development',
                          'production', 'testing', or 'default')

    Returns:
        Flask: Configured Flask application instance

    Called from: run.py (application entry point)
    """
    app = Flask(__name__)

    # Load configuration from config.py
    from config import config
    app.config.from_object(config[config_name])

    # Ensure instance folder exists
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)

    # Configure Flask-Login
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'

    # Initialize Flask-Scss for automatic SCSS compilation
    Scss(app, static_dir=app.config['SCSS_STATIC_DIR'], 
         asset_dir=app.config['SCSS_ASSET_DIR'])

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.tasks import tasks_bp
    from app.routes.main import main_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(main_bp)

    # Set up session timeout middleware
    setup_session_timeout(app)

    # Create database tables
    with app.app_context():
        db.create_all()

    return app


# --------------------

def setup_session_timeout(app):
    """
    Configure automatic session timeout functionality.

    Implements before_request handler to check session activity and logout
    users who have been inactive beyond the configured timeout period.

    Args:
        app (Flask): Flask application instance to configure

    Returns:
        None

    Called from: create_app()
    """

    @app.before_request
    def check_session_timeout():
        """
        Check if user session has expired due to inactivity.

        Compares current time with last activity timestamp. If timeout exceeded,
        clears session and forces re-authentication.
        """
        # Skip timeout check for static files and login pages
        if current_user.is_authenticated:
            now = datetime.utcnow()
            last_activity = session.get('last_activity')

            if last_activity:
                # Convert string back to datetime if needed
                if isinstance(last_activity, str):
                    last_activity = datetime.fromisoformat(last_activity)

                # Check if session has expired
                timeout = app.config['PERMANENT_SESSION_LIFETIME']
                if now - last_activity > timeout:
                    session.clear()
                    return None

            # Update last activity timestamp
            session['last_activity'] = now.isoformat()


# --------------------

@login_manager.user_loader
def load_user(user_id):
    """
    Flask-Login user loader callback.

    Retrieves user object from database based on user_id stored in session.
    Required by Flask-Login for session management.

    Args:
        user_id (str): User ID from session cookie

    Returns:
        User: User model instance or None if not found

    Called from: Flask-Login extension automatically
    """
    from app.models.user import User
    return User.query.get(int(user_id))
