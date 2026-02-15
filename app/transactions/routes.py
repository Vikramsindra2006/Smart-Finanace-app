"""
Routes for Transactions Blueprint
Handles transaction CRUD operations
"""

from datetime import datetime
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app.transactions import bp
from app.transactions.forms import TransactionForm, TransactionFilterForm
from app.extensions import db
from app.models import Transaction, Category


@bp.route('/')
@login_required
def list_transactions():
    """List all transactions with filtering and pagination"""
    
    # Get filter parameters from query string or form
    page = request.args.get('page', 1, type=int)
    type_filter = request.args.get('type', '')
    category_filter = request.args.get('category', '')
    month_filter = request.args.get('month', '')
    year_filter = request.args.get('year', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    # Build query
    query = current_user.transactions
    
    # Apply filters
    if type_filter:
        query = query.filter_by(type=type_filter)
    
    if category_filter:
        query = query.filter_by(category=category_filter)
    
    if month_filter:
        query = query.filter(db.extract('month', Transaction.date) == int(month_filter))
    
    if year_filter:
        query = query.filter(db.extract('year', Transaction.date) == int(year_filter))
    
    if date_from:
        try:
            from_date = datetime.strptime(date_from, '%Y-%m-%d').date()
            query = query.filter(Transaction.date >= from_date)
        except ValueError:
            pass
    
    if date_to:
        try:
            to_date = datetime.strptime(date_to, '%Y-%m-%d').date()
            query = query.filter(Transaction.date <= to_date)
        except ValueError:
            pass
    
    # Order by date descending
    query = query.order_by(Transaction.date.desc(), Transaction.created_at.desc())
    
    # Paginate
    per_page = 10
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    transactions = pagination.items
    
    # Get user's categories for filter form
    categories = Category.query.filter_by(user_id=current_user.id).order_by(Category.name).all()
    
    # Get available years from transactions
    years_query = db.session.query(
        db.extract('year', Transaction.date).label('year')
    ).filter_by(user_id=current_user.id).distinct().order_by('year').all()
    available_years = [int(y.year) for y in years_query]
    
    # If no years found, add current year
    if not available_years:
        available_years = [datetime.now().year]
    
    # Initialize filter form
    filter_form = TransactionFilterForm()
    filter_form.set_category_choices(categories)
    filter_form.set_year_choices(available_years)
    
    # Pre-populate form with current filters
    filter_form.type_filter.data = type_filter
    filter_form.category_filter.data = category_filter
    filter_form.month_filter.data = month_filter
    filter_form.year_filter.data = year_filter
    filter_form.date_from.data = date_from
    filter_form.date_to.data = date_to
    
    return render_template('transactions.html',
                           title='Transactions',
                           transactions=transactions,
                           pagination=pagination,
                           filter_form=filter_form,
                           categories=categories)


@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_transaction():
    """Add a new transaction"""
    
    form = TransactionForm()
    
    # Get user's categories for the form
    categories = Category.query.filter_by(user_id=current_user.id).order_by(Category.name).all()
    form.set_category_choices(categories)
    
    if form.validate_on_submit():
        transaction = Transaction(
            user_id=current_user.id,
            type=form.type.data,
            category=form.category.data,
            amount=float(form.amount.data),
            date=form.date.data,
            description=form.description.data
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        flash('Transaction added successfully.', 'success')
        return redirect(url_for('transactions.list_transactions'))
    
    return render_template('add_transaction.html',
                           title='Add Transaction',
                           form=form,
                           categories=categories)


@bp.route('/edit/<int:transaction_id>', methods=['GET', 'POST'])
@login_required
def edit_transaction(transaction_id):
    """Edit an existing transaction"""
    
    transaction = Transaction.query.get_or_404(transaction_id)
    
    # Ensure user owns this transaction
    if transaction.user_id != current_user.id:
        flash('You do not have permission to edit this transaction.', 'danger')
        return redirect(url_for('transactions.list_transactions'))
    
    form = TransactionForm(obj=transaction)
    
    # Get user's categories for the form
    categories = Category.query.filter_by(user_id=current_user.id).order_by(Category.name).all()
    form.set_category_choices(categories)
    
    if form.validate_on_submit():
        transaction.type = form.type.data
        transaction.category = form.category.data
        transaction.amount = float(form.amount.data)
        transaction.date = form.date.data
        transaction.description = form.description.data
        
        db.session.commit()
        
        flash('Transaction updated successfully.', 'success')
        return redirect(url_for('transactions.list_transactions'))
    
    return render_template('edit_transaction.html',
                           title='Edit Transaction',
                           form=form,
                           transaction=transaction,
                           categories=categories)


@bp.route('/delete/<int:transaction_id>', methods=['POST'])
@login_required
def delete_transaction(transaction_id):
    """Delete a transaction"""
    
    transaction = Transaction.query.get_or_404(transaction_id)
    
    # Ensure user owns this transaction
    if transaction.user_id != current_user.id:
        flash('You do not have permission to delete this transaction.', 'danger')
        return redirect(url_for('transactions.list_transactions'))
    
    db.session.delete(transaction)
    db.session.commit()
    
    flash('Transaction deleted successfully.', 'success')
    return redirect(url_for('transactions.list_transactions'))


@bp.route('/search')
@login_required
def search_transactions():
    """Search transactions by keyword"""
    
    query_text = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    
    if not query_text:
        return redirect(url_for('transactions.list_transactions'))
    
    # Search in description and category
    query = current_user.transactions.filter(
        db.or_(
            Transaction.description.ilike(f'%{query_text}%'),
            Transaction.category.ilike(f'%{query_text}%')
        )
    ).order_by(Transaction.date.desc())
    
    per_page = 10
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    transactions = pagination.items
    
    # Get user's categories for filter form
    categories = Category.query.filter_by(user_id=current_user.id).order_by(Category.name).all()
    
    # Get available years
    years_query = db.session.query(
        db.extract('year', Transaction.date).label('year')
    ).filter_by(user_id=current_user.id).distinct().order_by('year').all()
    available_years = [int(y.year) for y in years_query]
    
    if not available_years:
        available_years = [datetime.now().year]
    
    # Initialize filter form
    filter_form = TransactionFilterForm()
    filter_form.set_category_choices(categories)
    filter_form.set_year_choices(available_years)
    
    return render_template('transactions.html',
                           title=f'Search: {query_text}',
                           transactions=transactions,
                           pagination=pagination,
                           filter_form=filter_form,
                           categories=categories,
                           search_query=query_text)