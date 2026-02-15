"""
Routes for Reports Blueprint
Handles reports generation, filtering, and CSV export
"""

import io
from datetime import datetime, date
from flask import render_template, request, Response, flash, redirect, url_for
from flask_login import login_required, current_user

from app.reports import bp
from app.extensions import db
from app.models import Transaction, Category
from app.utils import (
    generate_all_charts,
    export_transactions_to_csv,
    get_transaction_summary,
    get_month_name
)


@bp.route('/')
@login_required
def reports():
    """Reports page with filtering and summary"""
    
    # Get filter parameters
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    category_filter = request.args.get('category', '')
    month_filter = request.args.get('month', '')
    year_filter = request.args.get('year', '')
    
    # Build query
    query = current_user.transactions
    
    # Parse and apply date filters
    start_date = None
    end_date = None
    
    if date_from:
        try:
            start_date = datetime.strptime(date_from, '%Y-%m-%d').date()
            query = query.filter(Transaction.date >= start_date)
        except ValueError:
            pass
    
    if date_to:
        try:
            end_date = datetime.strptime(date_to, '%Y-%m-%d').date()
            query = query.filter(Transaction.date <= end_date)
        except ValueError:
            pass
    
    if category_filter:
        query = query.filter_by(category=category_filter)
    
    if month_filter:
        query = query.filter(db.extract('month', Transaction.date) == int(month_filter))
    
    if year_filter:
        query = query.filter(db.extract('year', Transaction.date) == int(year_filter))
    
    # Order by date
    transactions = query.order_by(Transaction.date.desc()).all()
    
    # Calculate summary
    summary = get_transaction_summary(current_user.id, start_date, end_date)
    
    # Apply category filter to summary if specified
    if category_filter:
        category_total = sum(t.amount for t in transactions if t.type == 'Expense')
        summary['category_filtered_total'] = category_total
    
    # Get user's categories for filter
    categories = Category.query.filter_by(user_id=current_user.id).order_by(Category.name).all()
    
    # Get available years
    years_query = db.session.query(
        db.extract('year', Transaction.date).label('year')
    ).filter_by(user_id=current_user.id).distinct().order_by('year').all()
    available_years = [int(y.year) for y in years_query]
    
    if not available_years:
        available_years = [datetime.now().year]
    
    # Generate charts based on filtered data
    month = int(month_filter) if month_filter else datetime.now().month
    year = int(year_filter) if year_filter else datetime.now().year
    charts = generate_all_charts(current_user.id, month, year)
    
    return render_template('reports.html',
                           title='Reports',
                           transactions=transactions,
                           summary=summary,
                           categories=categories,
                           available_years=available_years,
                           charts=charts,
                           date_from=date_from,
                           date_to=date_to,
                           category_filter=category_filter,
                           month_filter=month_filter,
                           year_filter=year_filter,
                           month_name=get_month_name(int(month_filter)) if month_filter else None)


@bp.route('/export/csv')
@login_required
def export_csv():
    """Export transactions to CSV"""
    
    # Get filter parameters
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    category_filter = request.args.get('category', '')
    month_filter = request.args.get('month', '')
    year_filter = request.args.get('year', '')
    
    # Build query
    query = current_user.transactions
    
    if date_from:
        try:
            start_date = datetime.strptime(date_from, '%Y-%m-%d').date()
            query = query.filter(Transaction.date >= start_date)
        except ValueError:
            pass
    
    if date_to:
        try:
            end_date = datetime.strptime(date_to, '%Y-%m-%d').date()
            query = query.filter(Transaction.date <= end_date)
        except ValueError:
            pass
    
    if category_filter:
        query = query.filter_by(category=category_filter)
    
    if month_filter:
        query = query.filter(db.extract('month', Transaction.date) == int(month_filter))
    
    if year_filter:
        query = query.filter(db.extract('year', Transaction.date) == int(year_filter))
    
    transactions = query.order_by(Transaction.date.desc()).all()
    
    # Generate CSV content
    csv_content = export_transactions_to_csv(transactions)
    
    # Create filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'finance_report_{timestamp}.csv'
    
    # Return CSV response
    return Response(
        csv_content,
        mimetype='text/csv',
        headers={
            'Content-Disposition': f'attachment; filename={filename}'
        }
    )


@bp.route('/export/full')
@login_required
def export_full_csv():
    """Export all transactions to CSV"""
    
    transactions = current_user.transactions.order_by(Transaction.date.desc()).all()
    
    # Generate CSV content
    csv_content = export_transactions_to_csv(transactions)
    
    # Create filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'finance_full_report_{timestamp}.csv'
    
    # Return CSV response
    return Response(
        csv_content,
        mimetype='text/csv',
        headers={
            'Content-Disposition': f'attachment; filename={filename}'
        }
    )


@bp.route('/api/transactions')
@login_required
def api_transactions():
    """JSON API endpoint for transactions"""
    from flask import jsonify
    
    # Get filter parameters
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    category_filter = request.args.get('category', '')
    type_filter = request.args.get('type', '')
    
    # Build query
    query = current_user.transactions
    
    if date_from:
        try:
            start_date = datetime.strptime(date_from, '%Y-%m-%d').date()
            query = query.filter(Transaction.date >= start_date)
        except ValueError:
            pass
    
    if date_to:
        try:
            end_date = datetime.strptime(date_to, '%Y-%m-%d').date()
            query = query.filter(Transaction.date <= end_date)
        except ValueError:
            pass
    
    if category_filter:
        query = query.filter_by(category=category_filter)
    
    if type_filter:
        query = query.filter_by(type=type_filter)
    
    transactions = query.order_by(Transaction.date.desc()).all()
    
    # Convert to JSON
    data = []
    for t in transactions:
        data.append({
            'id': t.id,
            'type': t.type,
            'category': t.category,
            'amount': t.amount,
            'date': t.date.strftime('%Y-%m-%d'),
            'description': t.description or '',
            'created_at': t.created_at.strftime('%Y-%m-%d %H:%M:%S')
        })
    
    return jsonify({
        'success': True,
        'count': len(data),
        'transactions': data
    })