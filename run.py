"""
Personal Finance Manager - Application Entry Point
Run this file to start the Flask application
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from app import create_app
from app.extensions import db
from flask_migrate import Migrate

# Create application instance
app = create_app(os.environ.get('FLASK_ENV', 'development'))

# Initialize Flask-Migrate
migrate = Migrate(app, db)


@app.cli.command('init-db')
def init_db():
    """Initialize the database"""
    with app.app_context():
        db.create_all()
        print('Database initialized successfully!')


@app.cli.command('drop-db')
def drop_db():
    """Drop all database tables"""
    with app.app_context():
        db.drop_all()
        print('Database dropped successfully!')


if __name__ == '__main__':
    # Run the application
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000)),
        debug=os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    )