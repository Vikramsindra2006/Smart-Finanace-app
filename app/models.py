"""
Database models for Personal Finance Manager
Contains all SQLAlchemy model definitions
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db


class User(UserMixin, db.Model):
    """User model for authentication and data ownership"""
    
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    transactions = db.relationship('Transaction', backref='user', lazy='dynamic',
                                   cascade='all, delete-orphan')
    categories = db.relationship('Category', backref='user', lazy='dynamic',
                                 cascade='all, delete-orphan')
    budgets = db.relationship('Budget', backref='user', lazy='dynamic',
                              cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set user password"""
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        """Verify password against hash"""
        return check_password_hash(self.password_hash, password)
    
    def get_total_income(self, month=None, year=None):
        """Calculate total income for user, optionally filtered by month/year"""
        query = self.transactions.filter_by(type='Income')
        if month and year:
            query = query.filter(
                db.extract('month', Transaction.date) == month,
                db.extract('year', Transaction.date) == year
            )
        total = query.with_entities(db.func.sum(Transaction.amount)).scalar()
        return total or 0
    
    def get_total_expense(self, month=None, year=None):
        """Calculate total expense for user, optionally filtered by month/year"""
        query = self.transactions.filter_by(type='Expense')
        if month and year:
            query = query.filter(
                db.extract('month', Transaction.date) == month,
                db.extract('year', Transaction.date) == year
            )
        total = query.with_entities(db.func.sum(Transaction.amount)).scalar()
        return total or 0
    
    def get_balance(self):
        """Calculate current balance (income - expenses)"""
        total_income = self.get_total_income() or 0
        total_expense = self.get_total_expense() or 0
        return total_income - total_expense
    
    def __repr__(self):
        return f'<User {self.username}>'


class Transaction(db.Model):
    """Transaction model for income and expense records"""
    
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    type = db.Column(db.String(20), nullable=False)  # 'Income' or 'Expense'
    category = db.Column(db.String(50), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False, index=True)
    description = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<Transaction {self.type}: {self.amount}>'
    
    @property
    def is_income(self):
        return self.type == 'Income'
    
    @property
    def is_expense(self):
        return self.type == 'Expense'


class Category(db.Model):
    """Category model for user-defined transaction categories"""
    
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    name = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Ensure unique category names per user
    __table_args__ = (db.UniqueConstraint('user_id', 'name', name='unique_user_category'),)
    
    def __repr__(self):
        return f'<Category {self.name}>'


class Budget(db.Model):
    """Budget model for monthly budget tracking"""
    
    __tablename__ = 'budgets'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    month = db.Column(db.Integer, nullable=False)  # 1-12
    year = db.Column(db.Integer, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, 
                           onupdate=datetime.utcnow, nullable=False)
    
    # Ensure one budget per month per user
    __table_args__ = (db.UniqueConstraint('user_id', 'month', 'year', 
                                          name='unique_user_month_budget'),)
    
    def get_expenses(self):
        """Get total expenses for this budget period"""
        return db.session.query(db.func.sum(Transaction.amount)).filter(
            Transaction.user_id == self.user_id,
            Transaction.type == 'Expense',
            db.extract('month', Transaction.date) == self.month,
            db.extract('year', Transaction.date) == self.year
        ).scalar() or 0
    
    def get_remaining(self):
        """Get remaining budget amount"""
        expenses = self.get_expenses()
        return self.amount - expenses
    
    def get_percentage_used(self):
        """Get percentage of budget used"""
        if self.amount == 0:
            return 0
        expenses = self.get_expenses()
        return min(100, (expenses / self.amount) * 100)
    
    def is_exceeded(self):
        """Check if budget is exceeded"""
        return self.get_expenses() > self.amount
    
    def is_warning(self):
        """Check if budget usage is at warning level (80%)"""
        return self.get_percentage_used() >= 80 and not self.is_exceeded()
    
    def __repr__(self):
        return f'<Budget {self.month}/{self.year}: {self.amount}>'