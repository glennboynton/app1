#!/usr/bin/env python3
"""
Main Application Routes Module

Handles general application routes including home page and dashboard.

Routes:
    GET / - Application home/landing page
    GET /dashboard - User dashboard (requires authentication)

Author: Glenn Boynton vibe coded using Perplexity AI Workspace
Modified: October 29, 2025
"""

from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user

# Create main blueprint
main_bp = Blueprint('main', __name__)


# --------------------

@main_bp.route('/')
def index():
    """
    Application home page route.

    Landing page for the application. Redirects authenticated users to
    dashboard, shows welcome page to visitors.

    Methods:
        GET: Display home page

    Returns:
        Response: Rendered home template or redirect to dashboard

    Template: templates/index.html
    """
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('index.html')


# --------------------

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """
    User dashboard route.

    Main application interface showing task summary, statistics, and
    quick actions. Requires authentication via @login_required decorator.

    Methods:
        GET: Display dashboard

    Returns:
        Response: Rendered dashboard template

    Template: templates/dashboard.html
    """
    # Get task statistics for current user
    from app.models.task import Task

    tasks = current_user.tasks.all()
    total_tasks = len(tasks)
    completed_tasks = len([t for t in tasks if t.status == 'completed'])
    pending_tasks = len([t for t in tasks if t.status == 'pending'])
    in_progress_tasks = len([t for t in tasks if t.status == 'in_progress'])

    return render_template('dashboard.html',
                         total_tasks=total_tasks,
                         completed_tasks=completed_tasks,
                         pending_tasks=pending_tasks,
                         in_progress_tasks=in_progress_tasks)
