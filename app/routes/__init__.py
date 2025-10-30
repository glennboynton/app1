#!/usr/bin/env python3
"""
Routes Package Initialization

Imports blueprint modules for route organization.

Author: Glenn Boynton vibe coded using Perplexity AI Workspace
Modified: October 29, 2025
"""

from app.routes.auth import auth_bp
from app.routes.tasks import tasks_bp
from app.routes.main import main_bp

__all__ = ['auth_bp', 'tasks_bp', 'main_bp']
