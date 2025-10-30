#!/usr/bin/env python3
"""
Forms Package Initialization

Imports all form classes to make them available when importing from app.forms.

Author: Glenn Boynton vibe coded using Perplexity AI Workspace
Modified: October 29, 2025
"""

from app.forms.auth_forms import LoginForm, RegistrationForm
from app.forms.task_forms import TaskForm, TaskDependencyForm

__all__ = ['LoginForm', 'RegistrationForm', 'TaskForm', 'TaskDependencyForm']
