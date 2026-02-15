"""
Utility functions for Personal Finance Manager
Contains helper functions for charts, calculations, and data processing
"""

import os
import io
import base64
from datetime import datetime, date
from calendar import month_name

import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter
import numpy as np

from flask import current_app
from app.extensions import db
from app.models import Transaction, Budget


def get_month_name(month_number):
    """Get full month name from month number (1-12)"""
    return month_name[month_number]


def get_current_month_year():
    """Get current month and year as tuple"""
    now = datetime.now()
    return now.month, now.year


def ensure_charts_directory():
    """Ensure charts directory exists"""
    charts_dir = current_app.config['CHARTS_FOLDER']
    if not os.path.exists(charts_dir):
        os.makedirs(charts_dir)
    return charts_dir


def generate_pie_chart(user_id, month=None, year=None):
    """
    Generate pie chart comparing Income vs Expense
    Returns base64 encoded image string
    """
    # Query data
    query = db.session.query(
        Transaction.type,
        db.func.sum(Transaction.amount).label('total')
    ).filter_by(user_id=user_id)
    
    if month and year:
        query = query.filter(
            db.extract('month', Transaction.date) == month,
            db.extract('year', Transaction.date) == year
        )
    
    data = query.group_by(Transaction.type).all()
    
    if not data:
        return None
    
    # Prepare data for chart
    labels = [item.type for item in data]
    values = [item.total for item in data]
    colors = ['#28a745' if t == 'Income' else '#dc3545' for t in labels]
    
    # Create figure
    fig, ax = plt.subplots(figsize=(8, 6))
    wedges, texts, autotexts = ax.pie(
        values, 
        labels=labels, 
        colors=colors,
        autopct='%1.1f%%',
        startangle=90,
        explode=[0.02] * len(labels)
    )
    
    # Styling
    ax.set_title('Income vs Expense', fontsize=14, fontweight='bold', pad=20)
    plt.setp(autotexts, size=10, weight='bold', color='white')
    plt.setp(texts, size=11)
    
    # Save to buffer
    buffer = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close(fig)
    
    return image_base64


def generate_category_chart(user_id, month=None, year=None):
    """
    Generate bar chart showing expenses by category
    Returns base64 encoded image string
    """
    # Query expense data by category
    query = db.session.query(
        Transaction.category,
        db.func.sum(Transaction.amount).label('total')
    ).filter_by(user_id=user_id, type='Expense')
    
    if month and year:
        query = query.filter(
            db.extract('month', Transaction.date) == month,
            db.extract('year', Transaction.date) == year
        )
    
    data = query.group_by(Transaction.category).order_by(
        db.func.sum(Transaction.amount).desc()
    ).all()
    
    if not data:
        return None
    
    # Prepare data
    categories = [item.category for item in data]
    amounts = [item.total for item in data]
    
    # Create figure
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Color gradient
    colors = plt.cm.Reds(np.linspace(0.4, 0.9, len(categories)))
    
    bars = ax.barh(categories, amounts, color=colors)
    
    # Add value labels on bars
    for bar, amount in zip(bars, amounts):
        width = bar.get_width()
        ax.text(width, bar.get_y() + bar.get_height()/2,
                f'${amount:,.2f}',
                ha='left', va='center', fontsize=9, fontweight='bold')
    
    # Styling
    ax.set_xlabel('Amount ($)', fontsize=11, fontweight='bold')
    ax.set_title('Expenses by Category', fontsize=14, fontweight='bold', pad=20)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.invert_yaxis()  # Highest values at top
    
    plt.tight_layout()
    
    # Save to buffer
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close(fig)
    
    return image_base64


def generate_monthly_chart(user_id, year=None):
    """
    Generate line/bar chart showing monthly expenses for a year
    Returns base64 encoded image string
    """
    if not year:
        year = datetime.now().year
    
    # Query monthly expenses
    query = db.session.query(
        db.extract('month', Transaction.date).label('month'),
        db.func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.user_id == user_id,
        Transaction.type == 'Expense',
        db.extract('year', Transaction.date) == year
    ).group_by('month').order_by('month').all()
    
    # Prepare data (fill in missing months with 0)
    months = list(range(1, 13))
    amounts = [0] * 12
    
    for item in query:
        amounts[int(item.month) - 1] = item.total
    
    month_labels = [get_month_name(m)[:3] for m in months]
    
    # Create figure
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Create bar chart
    bars = ax.bar(month_labels, amounts, color='#007bff', alpha=0.7, edgecolor='navy')
    
    # Add trend line
    x_pos = np.arange(len(months))
    if any(amounts):
        z = np.polyfit(x_pos, amounts, 1)
        p = np.poly1d(z)
        ax.plot(x_pos, p(x_pos), "r--", alpha=0.8, linewidth=2, label='Trend')
    
    # Add value labels on bars
    for bar, amount in zip(bars, amounts):
        if amount > 0:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'${amount:,.0f}',
                    ha='center', va='bottom', fontsize=8)
    
    # Styling
    ax.set_xlabel('Month', fontsize=11, fontweight='bold')
    ax.set_ylabel('Amount ($)', fontsize=11, fontweight='bold')
    ax.set_title(f'Monthly Expenses - {year}', fontsize=14, fontweight='bold', pad=20)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_ylim(bottom=0)
    
    plt.tight_layout()
    
    # Save to buffer
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close(fig)
    
    return image_base64


def generate_all_charts(user_id, month=None, year=None):
    """
    Generate all charts for a user
    Returns dictionary of chart base64 strings
    """
    if not month or not year:
        month, year = get_current_month_year()
    
    return {
        'pie_chart': generate_pie_chart(user_id, month, year),
        'category_chart': generate_category_chart(user_id, month, year),
        'monthly_chart': generate_monthly_chart(user_id, year)
    }


def export_transactions_to_csv(transactions, include_headers=True):
    """
    Export transactions to CSV format
    Returns CSV string
    """
    import csv
    import io
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    if include_headers:
        writer.writerow(['Date', 'Type', 'Category', 'Amount', 'Description'])
    
    for transaction in transactions:
        writer.writerow([
            transaction.date.strftime('%Y-%m-%d'),
            transaction.type,
            transaction.category,
            f'{transaction.amount:.2f}',
            transaction.description or ''
        ])
    
    return output.getvalue()


def validate_password_strength(password):
    """
    Validate password strength
    Returns tuple (is_valid, message)
    """
    if len(password) < 8:
        return False, 'Password must be at least 8 characters long'
    
    if not any(c.isupper() for c in password):
        return False, 'Password must contain at least one uppercase letter'
    
    if not any(c.islower() for c in password):
        return False, 'Password must contain at least one lowercase letter'
    
    if not any(c.isdigit() for c in password):
        return False, 'Password must contain at least one digit'
    
    return True, 'Password is strong'


def get_budget_status(user_id, month=None, year=None):
    """
    Get budget status for a user
    Returns dictionary with budget information
    """
    if not month or not year:
        month, year = get_current_month_year()
    
    budget = Budget.query.filter_by(
        user_id=user_id,
        month=month,
        year=year
    ).first()
    
    if not budget:
        return {
            'has_budget': False,
            'month': month,
            'year': year,
            'month_name': get_month_name(month)
        }
    
    expenses = budget.get_expenses()
    remaining = budget.get_remaining()
    percentage = budget.get_percentage_used()
    
    return {
        'has_budget': True,
        'amount': budget.amount,
        'expenses': expenses,
        'remaining': remaining,
        'percentage': percentage,
        'is_exceeded': budget.is_exceeded(),
        'is_warning': budget.is_warning(),
        'month': month,
        'year': year,
        'month_name': get_month_name(month)
    }


def create_default_categories(user):
    """
    Create default categories for a new user
    """
    from app.models import Category
    
    default_categories = current_app.config.get('DEFAULT_CATEGORIES', [])
    
    for category_name in default_categories:
        # Check if category already exists
        existing = Category.query.filter_by(
            user_id=user.id,
            name=category_name
        ).first()
        
        if not existing:
            category = Category(user_id=user.id, name=category_name)
            db.session.add(category)
    
    db.session.commit()


def format_currency(amount):
    """Format amount as currency string"""
    return f'${amount:,.2f}'


def get_transaction_summary(user_id, start_date=None, end_date=None):
    """
    Get transaction summary for a date range
    Returns dictionary with summary statistics
    """
    query = Transaction.query.filter_by(user_id=user_id)
    
    if start_date:
        query = query.filter(Transaction.date >= start_date)
    if end_date:
        query = query.filter(Transaction.date <= end_date)
    
    transactions = query.all()
    
    income = sum(t.amount for t in transactions if t.type == 'Income')
    expense = sum(t.amount for t in transactions if t.type == 'Expense')
    
    # Category breakdown
    category_totals = {}
    for t in transactions:
        if t.type == 'Expense':
            category_totals[t.category] = category_totals.get(t.category, 0) + t.amount
    
    return {
        'total_transactions': len(transactions),
        'total_income': income,
        'total_expense': expense,
        'balance': income - expense,
        'category_breakdown': category_totals
    }