"""Database package for Gimnasio Antiguo.

This package exposes helper functions for database initialization and user management.
"""

from .db import (
    init_db,
    get_db_connection,
    create_user,
    get_user_by_email,
    get_user_by_id,
    create_subscription,
    register_attendance,
    get_attendance_count,
    get_user_subscription,
)
