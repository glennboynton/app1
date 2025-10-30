#!/usr/bin/env python3
# File: task_tracker_app/app/forms/task_forms.py
"""
Task Management Forms Module

Defines WTForms for task CRUD operations and dependency management. Implements
validation for task fields, date constraints, and dependency relationship rules.

Usage:
    from app.forms.task_forms import TaskForm, TaskDependencyForm
    form = TaskForm()
    if form.validate_on_submit():
        # Create or update task

Author: Glenn Boynton vibe coded using Perplexity AI Workspace
Modified: October 29, 2025
"""

from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateTimeLocalField, SubmitField
from wtforms.validators import DataRequired, Length, Optional
from datetime import datetime


class TaskForm(FlaskForm):
    """
    Task creation and editing form.

    Provides fields for all task attributes including title, description,
    status, priority, and due date. Used for both creating new tasks and
    updating existing ones.

    Fields:
        title: Task name/title (required, max 200 chars)
        description: Detailed task description (optional)
        status: Current task status (pending, in_progress, completed, blocked)
        priority: Task priority level (low, medium, high, critical)
        due_date: Optional deadline for task completion
        submit: Form submission button
    """

    title = StringField('Task Title', 
                       validators=[DataRequired(), Length(min=1, max=200)])

    description = TextAreaField('Description', 
                               validators=[Optional(), Length(max=5000)])

    status = SelectField('Status',
                        choices=[
                            ('pending', 'Pending'),
                            ('in_progress', 'In Progress'),
                            ('completed', 'Completed'),
                            ('blocked', 'Blocked')
                        ],
                        validators=[DataRequired()])

    priority = SelectField('Priority',
                          choices=[
                              ('low', 'Low'),
                              ('medium', 'Medium'),
                              ('high', 'High'),
                              ('critical', 'Critical')
                          ],
                          validators=[DataRequired()])

    due_date = DateTimeLocalField('Due Date',
                                 format='%Y-%m-%d',
                                 validators=[Optional()])

    submit = SubmitField('Save Task')

# --------------------

class TaskDependencyForm(FlaskForm):
    """
    Task dependency relationship form.

    Creates relationships between tasks for dependency tracking. Validates
    that prerequisite task exists and doesn't create circular dependencies.

    Fields:
        prerequisite_task_id: ID of task that must be completed first
        dependency_type: Type of relationship (prerequisite, corequisite, dependent)
        submit: Form submission button

    Note:
        Circular dependency validation is handled in the route handler using
        TaskDependency.validate_no_circular_dependency()
    """

    prerequisite_task_id = SelectField('Prerequisite Task',
                                      coerce=int,
                                      validators=[DataRequired()])

    dependency_type = SelectField('Dependency Type',
                                 choices=[
                                     ('prerequisite', 'Prerequisite - Must complete before'),
                                     ('corequisite', 'Corequisite - Should complete together'),
                                     ('dependent', 'Dependent - Will impact this task')
                                 ],
                                 validators=[DataRequired()])

    submit = SubmitField('Add Dependency')
