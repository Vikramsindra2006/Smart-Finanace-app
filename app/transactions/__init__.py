"""
Transactions Blueprint
Handles transaction CRUD operations and listing
"""

from flask import Blueprint

bp = Blueprint('transactions', __name__)

from app.transactions import routes  # Import routes after blueprint creation