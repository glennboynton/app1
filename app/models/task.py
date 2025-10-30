#!/usr/bin/env python3
"""
Task Model Module

Defines the Task model for tracking individual tasks and TaskDependency model
for managing task relationships (prerequisites, corequisites, dependents).
Implements comprehensive CRUD operations and dependency validation logic.

Usage:
    from app.models.task import Task, TaskDependency
    task = Task(title='Complete Report', user_id=1)
    db.session.add(task)
    db.session.commit()

Author: Glenn Boynton vibe coded using Perplexity AI Workspace
Modified: October 29, 2025
"""

from app import db
from datetime import datetime


class Task(db.Model):
    """
    Task model for tracking user tasks with status and dependencies.

    Each task belongs to a user and can have multiple dependencies on other
    tasks. Supports priority levels, due dates, and completion tracking.

    Attributes:
        id (int): Primary key
        title (str): Task title/name
        description (str): Detailed task description
        status (str): Current status (pending, in_progress, completed, blocked)
        priority (str): Priority level (low, medium, high, critical)
        due_date (datetime): Optional due date for task completion
        completed_at (datetime): Timestamp when task was completed
        created_at (datetime): Task creation timestamp
        updated_at (datetime): Last modification timestamp
        user_id (int): Foreign key to User model
        prerequisites (relationship): Tasks that must be completed first
        dependents (relationship): Tasks that depend on this task
    """

    __tablename__ = 'tasks'

    # Primary Key
    id = db.Column(db.Integer, primary_key=True)

    # Task Content Fields
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)

    # Status and Priority
    status = db.Column(db.String(20), default='pending', nullable=False)
    priority = db.Column(db.String(20), default='medium', nullable=False)

    # Dates
    due_date = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Foreign Key
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)

    # Relationships for task dependencies
    # Prerequisites: tasks that must be completed before this task
    prerequisites = db.relationship(
        'TaskDependency',
        foreign_keys='TaskDependency.dependent_task_id',
        backref='dependent_task_ref',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )

    # Dependents: tasks that depend on this task being completed
    dependents = db.relationship(
        'TaskDependency',
        foreign_keys='TaskDependency.prerequisite_task_id',
        backref='prerequisite_task_ref',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )


    # --------------------

    def get_prerequisite_tasks(self):
        """
        Retrieve all tasks that are prerequisites for this task.

        Queries the TaskDependency table to find all prerequisite relationships
        and returns the actual Task objects.

        Args:
            None

        Returns:
            list[Task]: List of Task objects that must be completed first

        Called from: Task detail view, dependency validation
        """
        prerequisite_ids = [dep.prerequisite_task_id for dep in self.prerequisites.all()]
        return Task.query.filter(Task.id.in_(prerequisite_ids)).all() if prerequisite_ids else []


    # --------------------

    def get_dependent_tasks(self):
        """
        Retrieve all tasks that depend on this task.

        Queries the TaskDependency table to find all dependent relationships
        and returns the actual Task objects.

        Args:
            None

        Returns:
            list[Task]: List of Task objects that require this task first

        Called from: Task detail view, completion impact analysis
        """
        dependent_ids = [dep.dependent_task_id for dep in self.dependents.all()]
        return Task.query.filter(Task.id.in_(dependent_ids)).all() if dependent_ids else []


    # --------------------

    def can_be_started(self):
        """
        Check if all prerequisites are completed.

        Validates that all prerequisite tasks have status 'completed' before
        allowing this task to be started.

        Args:
            None

        Returns:
            bool: True if all prerequisites completed or none exist, False otherwise

        Called from: Task status update validation
        """
        prerequisites = self.get_prerequisite_tasks()
        return all(task.status == 'completed' for task in prerequisites)


    # --------------------

    def mark_completed(self):
        """
        Mark task as completed with timestamp.

        Updates status to 'completed' and records completion time. Should only
        be called after validating prerequisites are satisfied.

        Args:
            None

        Returns:
            None

        Called from: Task update route when completing a task
        """
        self.status = 'completed'
        self.completed_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()


    # --------------------

    def __repr__(self):
        """String representation of Task instance."""
        return f'<Task {self.id}: {self.title}>'


# --------------------
class TaskDependency(db.Model):
    """
    Task dependency relationship model.

    Manages relationships between tasks including prerequisites (must be done
    before), corequisites (should be done together), and general dependencies.
    Prevents circular dependencies through validation.

    Attributes:
        id (int): Primary key
        prerequisite_task_id (int): ID of task that must be completed first
        dependent_task_id (int): ID of task that depends on prerequisite
        dependency_type (str): Type of dependency (prerequisite, corequisite, dependent)
        created_at (datetime): When dependency was created
    """    
    __tablename__ = 'task_dependencies'

    # Primary Key
    id = db.Column(db.Integer, primary_key=True)

    # Foreign Keys - establishing the dependency relationship
    prerequisite_task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=False, index=True)
    dependent_task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=False, index=True)

    # Dependency Type    
    dependency_type = db.Column(db.String(20), default='prerequisite', nullable=False)

    # Timestamp
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # These relationships are needed for template access
    prerequisite_task = db.relationship('Task', foreign_keys=[prerequisite_task_id])   # <<< Add this line
    dependent_task = db.relationship('Task', foreign_keys=[dependent_task_id])         # <<< Add this line

    # Ensure unique constraint - prevent duplicate dependencies
    __table_args__ = (
        db.UniqueConstraint('prerequisite_task_id', 'dependent_task_id', name='unique_dependency'),
    )

    # --------------------

    @staticmethod
    def validate_no_circular_dependency(prerequisite_id, dependent_id):
        """
        Validate that adding this dependency won't create a circular reference.

        Checks if the dependent task is already a prerequisite (directly or
        indirectly) of the prerequisite task, which would create a cycle.

        Args:
            prerequisite_id (int): ID of prerequisite task
            dependent_id (int): ID of dependent task

        Returns:
            bool: True if safe to add, False if would create circular dependency

        Called from: Dependency creation route before saving
        """
        # Check if dependent is already a prerequisite of prerequisite (direct or indirect)
        visited = set()
        to_check = [dependent_id]

        while to_check:
            current = to_check.pop()
            if current == prerequisite_id:
                return False  # Circular dependency detected

            if current in visited:
                continue

            visited.add(current)

            # Get all tasks that current task depends on
            dependencies = TaskDependency.query.filter_by(dependent_task_id=current).all()
            to_check.extend([dep.prerequisite_task_id for dep in dependencies])

        return True  # No circular dependency found


    # --------------------

    def __repr__(self):
        """String representation of TaskDependency instance."""
        return f'<TaskDependency: Task {self.dependent_task_id} depends on Task {self.prerequisite_task_id}>'
