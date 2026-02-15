"""
Application factory for Personal Finance Manager
Initializes Flask app with all extensions and blueprints
"""

import os
from flask import Flask, render_template
from config import config


def create_app(config_name=None):
    """Application factory function"""
    
    if not config_name:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    # Create Flask app instance
    app = Flask(__name__, 
                template_folder='templates',
                static_folder='static')
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    from app.extensions import db, login_manager, csrf
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    
    # Register blueprints
    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    from app.main import bp as main_bp
    app.register_blueprint(main_bp)
    
    from app.transactions import bp as transactions_bp
    app.register_blueprint(transactions_bp, url_prefix='/transactions')
    
    from app.reports import bp as reports_bp
    app.register_blueprint(reports_bp, url_prefix='/reports')
    
    # User loader for Flask-Login
    from app.models import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('base.html', 
                               error_title='404 - Page Not Found',
                               error_message='The page you are looking for does not exist.'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('base.html',
                               error_title='500 - Internal Server Error',
                               error_message='An unexpected error has occurred.'), 500
    
    # Create database tables and default data
    with app.app_context():
        # Ensure instance folder exists
        os.makedirs(app.instance_path, exist_ok=True)
        
        # Create all tables
        db.create_all()
        
        # Ensure charts directory exists
        from app.utils import ensure_charts_directory
        ensure_charts_directory()
    
    return app