#!/usr/bin/env python3
# File: task_tracker_app/app/routes/tasks.py
"""
Task Management Routes Module

Handles all task CRUD operations and dependency management. Implements task
creation, reading, updating, deletion, and dependency relationship management
with circular dependency prevention.

Author: Glenn Boynton vibe coded using Perplexity AI Workspace
Modified: October 29, 2025
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.models.task import Task, TaskDependency
from app.forms.task_forms import TaskForm, TaskDependencyForm

# Create tasks blueprint
tasks_bp = Blueprint('tasks', __name__, url_prefix='/tasks')

# --------------------

@tasks_bp.route('/')
@login_required
def list_tasks():
    """
    List all tasks for current user.

    Displays all tasks belonging to authenticated user with filtering and
    sorting options. Shows task status, priority, and due dates.

    Template: templates/tasks/list.html
    -----
    """
    status_filter = request.args.get('status', 'all')
    priority_filter = request.args.get('priority', 'all')

    query = current_user.tasks

    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    if priority_filter != 'all':
        query = query.filter_by(priority=priority_filter)

    tasks = query.order_by(Task.due_date.asc().nullslast(), Task.priority.desc()).all()

    return render_template('tasks/list.html', 
                          tasks=tasks,
                          status_filter=status_filter,
                          priority_filter=priority_filter)

# --------------------

@tasks_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_task():
    """
    Create new task route.

    Displays task creation form and processes new task submission. Associates
    task with current user and validates all required fields.

    Template: templates/tasks/create.html
    -----
    """
    form = TaskForm()

    if form.validate_on_submit():
        task = Task(
            title=form.title.data,
            description=form.description.data,
            status=form.status.data,
            priority=form.priority.data,
            due_date=form.due_date.data,
            user_id=current_user.id
        )
        db.session.add(task)
        db.session.commit()

        flash('Task created successfully!', 'success')
        return redirect(url_for('tasks.list_tasks'))

    return render_template('tasks/create.html', form=form)

# --------------------

@tasks_bp.route('/<int:task_id>')
@login_required
def view_task(task_id):
    """
    View task details route.

    Displays comprehensive task information including description, status,
    dependencies, and related tasks. Verifies user owns the task.

    Template: templates/tasks/view.html
    -----
    """
    task = Task.query.get_or_404(task_id)

    if task.user_id != current_user.id:
        abort(403)  # Forbidden

    prerequisites = task.get_prerequisite_tasks()
    dependents = task.get_dependent_tasks()

    return render_template('tasks/view.html',
                          task=task,
                          prerequisites=prerequisites,
                          dependents=dependents)

# --------------------

@tasks_bp.route('/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    """
    Edit task route.

    Displays task edit form pre-populated with current values. Validates
    prerequisite completion before allowing status changes. Updates task
    and handles completion timestamp.

    Template: templates/tasks/edit.html
    -----
    """
    task = Task.query.get_or_404(task_id)

    if task.user_id != current_user.id:
        abort(403)

    form = TaskForm(obj=task)

    if form.validate_on_submit():
        # Check if marking as completed
        if form.status.data == 'completed' and task.status != 'completed':
            if not task.can_be_started():
                flash('Cannot complete task: prerequisites not met.', 'danger')
                return render_template('tasks/edit.html', form=form, task=task)
            task.mark_completed()
        else:
            task.status = form.status.data

        # Update other fields
        task.title = form.title.data
        task.description = form.description.data
        task.priority = form.priority.data
        task.due_date = form.due_date.data

        db.session.commit()
        flash('Task updated successfully!', 'success')
        return redirect(url_for('tasks.view_task', task_id=task.id))

    return render_template('tasks/edit.html', form=form, task=task)

# --------------------

@tasks_bp.route('/<int:task_id>/delete', methods=['POST'])
@login_required
def delete_task(task_id):
    """
    Delete task route.

    Removes task and all associated dependencies from database. Verifies
    user ownership before deletion. CASCADE deletes handle dependency cleanup.
    -----
    """
    task = Task.query.get_or_404(task_id)

    if task.user_id != current_user.id:
        abort(403)

    db.session.delete(task)
    db.session.commit()

    flash('Task deleted successfully!', 'success')
    return redirect(url_for('tasks.list_tasks'))

# --------------------
@tasks_bp.route('/<int:task_id>/dependencies', methods=['GET', 'POST'])
@login_required
def manage_dependencies(task_id):
    """
    Manage task dependencies route.

    Displays dependency management interface and handles adding new dependencies.
    Validates circular dependency prevention and user ownership.

    Template: templates/tasks/dependencies.html
    -----
    """
    task = Task.query.get_or_404(task_id)

    if task.user_id != current_user.id:
        abort(403)

    form = TaskDependencyForm()

    # Choices for prerequisites: All tasks for this user except the current task
    available_tasks = Task.query.filter(
        Task.user_id == current_user.id,
        Task.id != task_id
    ).all()
    form.prerequisite_task_id.choices = [(t.id, t.title) for t in available_tasks]

    if form.validate_on_submit():
        prerequisite_id = form.prerequisite_task_id.data
        dep_type = form.dependency_type.data
        if dep_type == 'none':
            # Delete the relationship if it exists
            dep_to_rm = TaskDependency.query.filter_by(
                prerequisite_task_id=prerequisite_id,
                dependent_task_id=task_id
            ).first()
            if dep_to_rm:
                db.session.delete(dep_to_rm)
                db.session.commit()
                flash('Dependency removed successfully!', 'success')
            else:
                flash('No dependency to remove.', 'info')
            return redirect(url_for('tasks.manage_dependencies', task_id=task_id))
        else:
            # Existing add/update logic
            if not TaskDependency.validate_no_circular_dependency(prerequisite_id, task_id):
                flash('Cannot add dependency: would create circular reference.', 'danger')
            else:
                existing = TaskDependency.query.filter_by(
                    prerequisite_task_id=prerequisite_id,
                    dependent_task_id=task_id
                ).first()
                if existing:
                    existing.dependency_type = dep_type
                    db.session.commit()
                    flash('Dependency type updated.', 'success')
                else:
                    dependency = TaskDependency(
                        prerequisite_task_id=prerequisite_id,
                        dependent_task_id=task_id,
                        dependency_type=dep_type
                    )
                    db.session.add(dependency)
                    db.session.commit()
                    flash('Dependency added successfully!', 'success')
            return redirect(url_for('tasks.manage_dependencies', task_id=task_id))

    current_dependencies = TaskDependency.query.filter_by(dependent_task_id=task_id).all()
    dependents = task.get_dependent_tasks()
    return render_template('tasks/dependencies.html',
                          task=task,
                          form=form,
                          current_dependencies=current_dependencies,
                          dependents=dependents)

# --------------------

@tasks_bp.route('/dependencies/<int:dependency_id>/delete', methods=['POST'])
@login_required
def delete_dependency(dependency_id):
    """
    Delete task dependency route.

    Removes dependency relationship between tasks. Verifies user owns the
    dependent task before allowing deletion.
    -----
    """
    dependency = TaskDependency.query.get_or_404(dependency_id)
    task = Task.query.get(dependency.dependent_task_id)

    if task.user_id != current_user.id:
        abort(403)

    task_id = dependency.dependent_task_id

    db.session.delete(dependency)
    db.session.commit()

    flash('Dependency removed successfully!', 'success')
    return redirect(url_for('tasks.manage_dependencies', task_id=task_id))
