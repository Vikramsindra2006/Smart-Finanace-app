# Personal Finance Manager

A complete, production-ready web application for managing personal finances. Built with Flask, SQLAlchemy, and Bootstrap 5.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## Features

### Core Features
- **User Authentication**: Secure registration, login, and logout with password hashing
- **Dashboard**: Visual overview of finances with real-time statistics and charts
- **Transaction Management**: Add, edit, delete, and filter transactions
- **Category Management**: Predefined and custom categories per user
- **Budget System**: Set monthly budgets with usage tracking and alerts
- **Reports**: Generate detailed reports with filtering and CSV export

### Security Features
- CSRF protection on all forms
- Secure password hashing with Werkzeug
- Session management with Flask-Login
- Environment variable configuration
- Input validation and sanitization

### Visual Features
- Interactive charts (Pie, Bar, Line) using Matplotlib
- Responsive Bootstrap 5 UI
- Progress bars for budget tracking
- Color-coded income/expense indicators
- Mobile-friendly design

## Tech Stack

- **Backend**: Python 3.11+, Flask 3.0
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login, Werkzeug Security
- **Forms**: Flask-WTF with CSRF protection
- **Charts**: Matplotlib
- **Frontend**: Bootstrap 5, Bootstrap Icons
- **Environment**: python-dotenv

## Project Structure

```
finance_manager/
│
├── run.py                  # Application entry point
├── config.py               # Configuration settings
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables
├── README.md               # This file
│
├── instance/
│   └── finance.db          # SQLite database
│
├── app/
│   ├── __init__.py         # App factory
│   ├── models.py           # Database models
│   ├── extensions.py       # Flask extensions
│   ├── utils.py            # Utility functions
│   │
│   ├── auth/               # Authentication blueprint
│   │   ├── routes.py
│   │   ├── forms.py
│   │   └── __init__.py
│   │
│   ├── main/               # Main blueprint
│   │   ├── routes.py
│   │   └── __init__.py
│   │
│   ├── transactions/       # Transactions blueprint
│   │   ├── routes.py
│   │   ├── forms.py
│   │   └── __init__.py
│   │
│   ├── reports/            # Reports blueprint
│   │   ├── routes.py
│   │   └── __init__.py
│   │
│   ├── static/             # Static files
│   │   ├── css/style.css
│   │   ├── js/main.js
│   │   └── charts/         # Generated charts
│   │
│   └── templates/          # HTML templates
│       ├── base.html
│       ├── navbar.html
│       ├── dashboard.html
│       ├── transactions.html
│       ├── reports.html
│       ├── budget.html
│       └── auth/
│           ├── login.html
│           └── register.html
```

## Installation

### Prerequisites
- Python 3.11 or higher
- pip (Python package manager)

### Step 1: Clone or Download
```bash
cd finance_manager
```

### Step 2: Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Create a `.env` file in the root directory:

```env
SECRET_KEY=your-super-secret-key-change-this-in-production
FLASK_APP=run.py
FLASK_ENV=development
DATABASE_URL=sqlite:///finance.db
```

**Important**: Change `SECRET_KEY` to a secure random string in production!

### Step 5: Initialize Database
```bash
# Using Flask CLI
flask init-db

# Or simply run the application (database will be created automatically)
python run.py
```

### Step 6: Run the Application
```bash
python run.py
```

The application will be available at: **http://localhost:5000**

## Usage

### First Time Setup
1. Register a new account at `/auth/register`
2. Login with your credentials
3. Default categories will be created automatically
4. Start adding transactions!

### Dashboard
- View total income, expenses, and balance
- See current month's summary
- Track budget usage with visual progress bars
- View recent transactions
- See interactive charts

### Transactions
- Add income or expense transactions
- Categorize transactions
- Edit or delete existing transactions
- Filter by date, month, category, or type
- Search transactions by keyword
- Paginated transaction list

### Budget Management
- Set monthly budgets
- Track spending against budget
- Get warnings at 80% usage
- Get alerts when budget is exceeded
- View budget history

### Reports
- Filter by date range, category, or month
- View summary statistics
- Generate visual charts
- Export to CSV
- JSON API endpoint available

### Categories
- Predefined categories: Food, Travel, Rent, Salary, Shopping, Bills, Entertainment, Healthcare, Education, Other
- Add custom categories
- Delete unused categories

## API Endpoints

### Authentication
- `GET/POST /auth/register` - User registration
- `GET/POST /auth/login` - User login
- `GET /auth/logout` - User logout

### Main
- `GET /` - Home (redirects to dashboard)
- `GET /dashboard` - Main dashboard
- `GET /budget` - Budget management
- `GET /categories` - Category management

### Transactions
- `GET /transactions/` - List all transactions
- `GET /transactions/add` - Add new transaction
- `GET/POST /transactions/edit/<id>` - Edit transaction
- `POST /transactions/delete/<id>` - Delete transaction
- `GET /transactions/search?q=<query>` - Search transactions

### Reports
- `GET /reports/` - Reports page
- `GET /reports/export/csv` - Export filtered data to CSV
- `GET /reports/export/full` - Export all data to CSV
- `GET /reports/api/transactions` - JSON API endpoint

## Configuration Options

Edit `config.py` to customize:

```python
# Items per page in transaction list
ITEMS_PER_PAGE = 10

# Default transaction categories
DEFAULT_CATEGORIES = [
    'Food', 'Travel', 'Rent', 'Salary', 
    'Shopping', 'Bills', 'Entertainment', 
    'Healthcare', 'Education', 'Other'
]

# Session lifetime
PERMANENT_SESSION_LIFETIME = timedelta(days=7)
```

## Security Considerations

1. **Change SECRET_KEY**: Always change the secret key in production
2. **Use HTTPS**: Deploy with HTTPS in production
3. **Environment Variables**: Never commit `.env` files with real credentials
4. **Password Requirements**: Minimum 8 characters with uppercase, lowercase, and numbers
5. **CSRF Protection**: All forms include CSRF tokens
6. **Session Security**: Configure secure session cookies in production

## Production Deployment

### Using Gunicorn
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 "run:create_app('production')"
```

### Environment Variables for Production
```env
SECRET_KEY=your-very-secure-random-secret-key
FLASK_ENV=production
DATABASE_URL=sqlite:///finance.db
# Or use PostgreSQL
# DATABASE_URL=postgresql://user:password@localhost/finance_db
```

### Docker Deployment (Optional)
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "run.py"]
```

## Development

### Running Tests
```bash
# Add tests to tests/ directory
pytest
```

### Database Migrations
```bash
# Initialize migrations (if using Flask-Migrate)
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### Code Style
```bash
# Format with black
black app/

# Lint with flake8
flake8 app/
```

## Troubleshooting

### Database Issues
```bash
# Reset database
rm instance/finance.db
python run.py  # Will recreate database
```

### Chart Generation Issues
Ensure matplotlib is properly installed:
```bash
pip install --upgrade matplotlib
```

### Permission Errors
Ensure the `instance/` and `app/static/charts/` directories are writable:
```bash
chmod -R 755 instance/
chmod -R 755 app/static/charts/
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature-name`)
3. Commit changes (`git commit -am 'Add feature'`)
4. Push to branch (`git push origin feature-name`)
5. Create a Pull Request

## License

This project is licensed under the MIT License.

## Acknowledgments

- Flask - Web framework
- Bootstrap 5 - Frontend framework
- SQLAlchemy - ORM
- Matplotlib - Chart generation
- Bootstrap Icons - Icon library

## Support

For issues or questions, please check the troubleshooting section or create an issue.

---

**Happy Budgeting!**