"""
Main Blueprint
Handles dashboard, home page, and core application routes
"""

from flask import Blueprint

bp = Blueprint('main', __name__)

from app.main import routes  # Import routes after blueprint creation