#!/usr/bin/env python3
"""
Flask Application Entry Point

Main script to run the Flask application. Creates the Flask app instance using
the application factory pattern and starts the development server.

Usage:
    python run.py

    Or with Flask CLI:
    export FLASK_APP=run.py
    flask run

Author: Glenn Boynton vibe coded using Perplexity AI Workspace
Modified: October 29, 2025
"""

import os
from app import create_app

# Determine environment from FLASK_ENV variable
config_name = os.environ.get('FLASK_ENV', 'development')

# Create application instance
app = create_app(config_name)


if __name__ == '__main__':
    """
    Run Flask development server.

    Starts the Flask built-in development server. In production, use a
    proper WSGI server like Gunicorn or uWSGI instead.
    """
    # Run with debug mode based on config
    # app.run(host='0.0.0.0', port=5000)
    app.run(host='0.0.0.0', port=5000, ssl_context=('cert.pem', 'key.pem'))
