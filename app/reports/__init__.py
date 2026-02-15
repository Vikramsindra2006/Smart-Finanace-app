"""
Reports Blueprint
Handles reports generation, charts, and CSV export
"""

from flask import Blueprint

bp = Blueprint('reports', __name__)

from app.reports import routes  # Import routes after blueprint creation