#!/usr/bin/env python3
"""
Flask Application Configuration Module

This module defines configuration classes for different environments (development,
testing, production). It loads environment variables securely using python-dotenv
and sets up security parameters including session management, CSRF protection,
and database configuration.

Usage:
    Configuration is loaded automatically by the Flask application factory based
    on the FLASK_ENV environment variable.

Author: Glenn Boynton vibe coded using Perplexity AI Workspace
Modified: October 29, 2025
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """
    Base configuration class with common settings.

    Contains default configuration values that apply across all environments.
    Child classes override specific values for their respective environments.
    """

    # Flask Core Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'

    # Database Configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'instance', 'task_tracker.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session Configuration - timeout after 30 minutes of inactivity
    SESSION_COOKIE_SECURE = True  # Requires HTTPS
    SESSION_COOKIE_HTTPONLY = True  # Prevents JavaScript access
    SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF protection
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=int(os.environ.get('PERMANENT_SESSION_LIFETIME', 1800)))

    # CSRF Protection
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = int(os.environ.get('WTF_CSRF_TIME_LIMIT', 3000))

    # Flask-Scss Configuration
    SCSS_STATIC_DIR = os.path.join(os.path.dirname(__file__), 'app/static')
    SCSS_ASSET_DIR = os.path.join(os.path.dirname(__file__), 'app/static/scss')

    # Password hashing configuration (for Werkzeug)
    PASSWORD_HASH_METHOD = 'pbkdf2:sha256'
    PASSWORD_SALT_LENGTH = 16


# --------------------

class DevelopmentConfig(Config):
    """
    Development environment configuration.

    Used during local development. Includes debug mode and relaxed security
    for easier development workflow.
    """
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False  # Allow HTTP in development


# --------------------

class ProductionConfig(Config):
    """
    Production environment configuration.

    Used in production deployments. Enforces strict security settings and
    optimizations for performance.
    """
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True  # Enforce HTTPS

    # Override with production database URL
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')


# --------------------

class TestingConfig(Config):
    """
    Testing environment configuration.

    Used during automated testing. Uses in-memory database and disables
    CSRF protection for easier test writing.
    """
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


# --------------------

# Configuration dictionary for easy access
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
