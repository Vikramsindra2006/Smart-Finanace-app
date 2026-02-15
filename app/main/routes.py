"""
Routes for Main Blueprint
Handles dashboard, home page, budget management
"""

from datetime import datetime
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app.main import bp
from app.extensions import db
from app.models import Transaction, Budget, Category
from app.utils import (
    generate_all_charts, 
    get_budget_status, 
    get_current_month_year,
    get_month_name
)


@bp.route('/')
def index():
    """Home page - redirect to dashboard if logged in, else to login"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))


@bp.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard with overview of finances"""
    
    # Get current month and year
    current_month, current_year = get_current_month_year()
    
    # Get summary statistics
    total_income = current_user.get_total_income()
    total_expense = current_user.get_total_expense()
    current_balance = current_user.get_balance()
    
    # Get current month statistics
    month_income = current_user.get_total_income(current_month, current_year)
    month_expense = current_user.get_total_expense(current_month, current_year)
    
    # Get budget status
    budget_status = get_budget_status(current_user.id, current_month, current_year)
    
    # Get recent transactions (last 5)
    recent_transactions = current_user.transactions.order_by(
        Transaction.date.desc()
    ).limit(5).all()
    
    # Generate charts
    charts = generate_all_charts(current_user.id, current_month, current_year)
    
    return render_template('dashboard.html',
                           title='Dashboard',
                           total_income=total_income,
                           total_expense=total_expense,
                           current_balance=current_balance,
                           month_income=month_income,
                           month_expense=month_expense,
                           budget_status=budget_status,
                           recent_transactions=recent_transactions,
                           charts=charts,
                           current_month=get_month_name(current_month),
                           current_year=current_year)


@bp.route('/budget', methods=['GET', 'POST'])
@login_required
def budget():
    """Budget management page"""
    
    if request.method == 'POST':
        # Handle budget creation/update
        month = int(request.form.get('month', datetime.now().month))
        year = int(request.form.get('year', datetime.now().year))
        amount = float(request.form.get('amount', 0))
        
        if amount <= 0:
            flash('Budget amount must be greater than zero.', 'danger')
            return redirect(url_for('main.budget'))
        
        # Check if budget already exists for this month
        existing_budget = Budget.query.filter_by(
            user_id=current_user.id,
            month=month,
            year=year
        ).first()
        
        if existing_budget:
            # Update existing budget
            existing_budget.amount = amount
            flash(f'Budget updated for {get_month_name(month)} {year}.', 'success')
        else:
            # Create new budget
            new_budget = Budget(
                user_id=current_user.id,
                month=month,
                year=year,
                amount=amount
            )
            db.session.add(new_budget)
            flash(f'Budget set for {get_month_name(month)} {year}.', 'success')
        
        db.session.commit()
        return redirect(url_for('main.budget'))
    
    # Get all budgets for the user
    budgets = Budget.query.filter_by(user_id=current_user.id).order_by(
        Budget.year.desc(),
        Budget.month.desc()
    ).all()
    
    # Get current budget status
    current_month, current_year = get_current_month_year()
    current_budget_status = get_budget_status(current_user.id, current_month, current_year)
    
    # Generate month and year options
    months = [(i, get_month_name(i)) for i in range(1, 13)]
    years = list(range(current_year - 2, current_year + 3))
    
    return render_template('budget.html',
                           title='Budget Management',
                           budgets=budgets,
                           current_budget_status=current_budget_status,
                           months=months,
                           years=years,
                           current_month=current_month,
                           current_year=current_year)


@bp.route('/budget/delete/<int:budget_id>', methods=['POST'])
@login_required
def delete_budget(budget_id):
    """Delete a budget"""
    budget = Budget.query.get_or_404(budget_id)
    
    # Ensure user owns this budget
    if budget.user_id != current_user.id:
        flash('You do not have permission to delete this budget.', 'danger')
        return redirect(url_for('main.budget'))
    
    db.session.delete(budget)
    db.session.commit()
    
    flash('Budget deleted successfully.', 'success')
    return redirect(url_for('main.budget'))


@bp.route('/categories')
@login_required
def categories():
    """View and manage categories"""
    user_categories = Category.query.filter_by(user_id=current_user.id).order_by(
        Category.name
    ).all()
    
    return render_template('categories.html',
                           title='Categories',
                           categories=user_categories)


@bp.route('/categories/add', methods=['POST'])
@login_required
def add_category():
    """Add a new custom category"""
    name = request.form.get('name', '').strip()
    
    if not name:
        flash('Category name is required.', 'danger')
        return redirect(url_for('main.categories'))
    
    # Check if category already exists
    existing = Category.query.filter_by(
        user_id=current_user.id,
        name=name
    ).first()
    
    if existing:
        flash('Category already exists.', 'warning')
        return redirect(url_for('main.categories'))
    
    # Create new category
    category = Category(user_id=current_user.id, name=name)
    db.session.add(category)
    db.session.commit()
    
    flash(f'Category "{name}" added successfully.', 'success')
    return redirect(url_for('main.categories'))


@bp.route('/categories/delete/<int:category_id>', methods=['POST'])
@login_required
def delete_category(category_id):
    """Delete a category"""
    category = Category.query.get_or_404(category_id)
    
    # Ensure user owns this category
    if category.user_id != current_user.id:
        flash('You do not have permission to delete this category.', 'danger')
        return redirect(url_for('main.categories'))
    
    # Check if category is in use
    transactions_using = Transaction.query.filter_by(
        user_id=current_user.id,
        category=category.name
    ).count()
    
    if transactions_using > 0:
        flash(f'Cannot delete category "{category.name}" - it is used in {transactions_using} transaction(s).', 'danger')
        return redirect(url_for('main.categories'))
    
    db.session.delete(category)
    db.session.commit()
    
    flash(f'Category "{category.name}" deleted successfully.', 'success')
    return redirect(url_for('main.categories'))