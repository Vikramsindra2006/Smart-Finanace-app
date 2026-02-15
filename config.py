"""
Configuration module for Personal Finance Manager
Contains all application configuration settings
"""

import os
from datetime import timedelta

# Base directory of the application
basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration class with common settings"""
    
    # Security settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database settings
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'instance', 'finance.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session settings
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    
    # Flask-WTF settings
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600  # 1 hour
    
    # Application settings
    APP_NAME = 'Personal Finance Manager'
    ITEMS_PER_PAGE = 10
    
    # Chart settings
    CHARTS_FOLDER = os.path.join(basedir, 'app', 'static', 'charts')
    
    # Predefined transaction categories
    DEFAULT_CATEGORIES = [
        'Food',
        'Travel',
        'Rent',
        'Salary',
        'Shopping',
        'Bills',
        'Entertainment',
        'Healthcare',
        'Education',
        'Other'
    ]


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = 'development'


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = 'production'
    # In production, ensure SECRET_KEY is set via environment variable
    WTF_CSRF_ENABLED = True


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}