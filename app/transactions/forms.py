"""
Forms for Transactions Blueprint
"""

from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DecimalField, DateField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Optional
from datetime import date


class TransactionForm(FlaskForm):
    """Form for adding/editing transactions"""
    
    type = SelectField('Type', validators=[DataRequired()], choices=[
        ('Income', 'Income'),
        ('Expense', 'Expense')
    ])
    
    category = SelectField('Category', validators=[DataRequired()], coerce=str)
    
    amount = DecimalField('Amount', validators=[
        DataRequired(message='Amount is required'),
        NumberRange(min=0.01, message='Amount must be greater than 0')
    ], places=2)
    
    date = DateField('Date', validators=[DataRequired()], default=date.today)
    
    description = TextAreaField('Description', validators=[Optional()])
    
    submit = SubmitField('Save Transaction')
    
    def set_category_choices(self, categories):
        """Set category choices from user's categories"""
        self.category.choices = [(cat.name, cat.name) for cat in categories]


class TransactionFilterForm(FlaskForm):
    """Form for filtering transactions"""
    
    type_filter = SelectField('Type', choices=[
        ('', 'All Types'),
        ('Income', 'Income'),
        ('Expense', 'Expense')
    ], validators=[Optional()])
    
    category_filter = SelectField('Category', validators=[Optional()], coerce=str)
    
    month_filter = SelectField('Month', choices=[
        ('', 'All Months'),
        ('1', 'January'), ('2', 'February'), ('3', 'March'),
        ('4', 'April'), ('5', 'May'), ('6', 'June'),
        ('7', 'July'), ('8', 'August'), ('9', 'September'),
        ('10', 'October'), ('11', 'November'), ('12', 'December')
    ], validators=[Optional()])
    
    year_filter = SelectField('Year', validators=[Optional()], coerce=str)
    
    date_from = DateField('From Date', validators=[Optional()])
    date_to = DateField('To Date', validators=[Optional()])
    
    submit = SubmitField('Filter')
    
    def set_category_choices(self, categories):
        """Set category choices from user's categories"""
        choices = [('', 'All Categories')]
        choices.extend([(cat.name, cat.name) for cat in categories])
        self.category_filter.choices = choices
    
    def set_year_choices(self, years):
        """Set year choices"""
        choices = [('', 'All Years')]
        choices.extend([(str(y), str(y)) for y in years])
        self.year_filter.choices = choices