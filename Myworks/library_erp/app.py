from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from library_erp.models import db, User, Book, Member, Transaction
from config import Config
from datetime import datetime, timedelta
import sqlite3

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Sample data initialization
def init_db():
    with app.app_context():
        db.create_all()
        
        # Create admin and sample user if they don't exist
        if not User.query.filter_by(username='adm').first():
            admin = User(username='adm', password=generate_password_hash('adm'), is_admin=True)
            db.session.add(admin)
        
        if not User.query.filter_by(username='user').first():
            user = User(username='user', password=generate_password_hash('user'), is_admin=False)
            db.session.add(user)
        
        # Add sample books
        if not Book.query.first():
            books = [
                Book(serial_no='SC(B)000001', name='Science Book 1', author='Author A', category='Science', cost=500),
                Book(serial_no='EC(B)000001', name='Economics Book 1', author='Author B', category='Economics', cost=300),
                Book(serial_no='FC(B)000001', name='Fiction Book 1', author='Author C', category='Fiction', cost=400),
            ]
            db.session.add_all(books)
        
        db.session.commit()

# Routes
@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            if user.is_admin:
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid credentials', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        return redirect(url_for('user_dashboard'))
    
    total_books = Book.query.count()
    total_members = Member.query.count()
    active_issues = Transaction.query.filter_by(status='Issued').count()
    
    return render_template('admin_dashboard.html', 
                         total_books=total_books,
                         total_members=total_members,
                         active_issues=active_issues)

@app.route('/user/dashboard')
@login_required
def user_dashboard():
    total_books = Book.query.count()
    available_books = Book.query.filter_by(status='Available').count()
    
    return render_template('user_dashboard.html',
                         total_books=total_books,
                         available_books=available_books)

@app.route('/transactions')
@login_required
def transactions():
    return render_template('transactions.html')

@app.route('/book/available', methods=['GET', 'POST'])
@login_required
def book_available():
    if request.method == 'POST':
        book_name = request.form.get('book_name')
        author = request.form.get('author')
        
        # Search logic
        query = Book.query
        if book_name:
            query = query.filter(Book.name.ilike(f'%{book_name}%'))
        if author:
            query = query.filter(Book.author.ilike(f'%{author}%'))
        
        books = query.all()
        return render_template('book_available.html', books=books, search=True)
    
    return render_template('book_available.html')

@app.route('/book/issue', methods=['GET', 'POST'])
@login_required
def book_issue():
    if request.method == 'POST':
        book_name = request.form.get('book_name')
        author = request.form.get('author')
        issue_date_str = request.form.get('issue_date')
        return_date_str = request.form.get('return_date')
        
        # Validate dates
        try:
            issue_date = datetime.strptime(issue_date_str, '%Y-%m-%d').date()
            return_date = datetime.strptime(return_date_str, '%Y-%m-%d').date()
            
            if issue_date < datetime.now().date():
                flash('Issue date cannot be in the past', 'error')
                return redirect(url_for('book_issue'))
            
            if return_date > issue_date + timedelta(days=15):
                flash('Return date cannot be more than 15 days from issue date', 'error')
                return redirect(url_for('book_issue'))
            
            # Here you would typically create a transaction
            flash('Book issued successfully!', 'success')
            return redirect(url_for('confirmation'))
            
        except ValueError:
            flash('Invalid date format', 'error')
    
    # Set default dates
    default_issue = datetime.now().date()
    default_return = default_issue + timedelta(days=15)
    
    return render_template('book_issue.html', 
                         default_issue=default_issue,
                         default_return=default_return)

@app.route('/book/return', methods=['GET', 'POST'])
@login_required
def return_book():
    if request.method == 'POST':
        book_name = request.form.get('book_name')
        serial_no = request.form.get('serial_no')
        actual_return_date_str = request.form.get('actual_return_date')
        
        # Validate and process return
        try:
            actual_return_date = datetime.strptime(actual_return_date_str, '%Y-%m-%d').date()
            
            # Calculate fine logic would go here
            flash('Book return processed successfully!', 'success')
            return redirect(url_for('pay_fine'))
            
        except ValueError:
            flash('Invalid date format', 'error')
    
    return render_template('return_book.html')

@app.route('/pay/fine', methods=['GET', 'POST'])
@login_required
def pay_fine():
    if request.method == 'POST':
        fine_paid = request.form.get('fine_paid')
        
        if fine_paid:
            flash('Fine paid successfully!', 'success')
            return redirect(url_for('confirmation'))
        else:
            flash('Please confirm fine payment', 'error')
    
    return render_template('pay_fine.html')

@app.route('/reports')
@login_required
def reports():
    books = Book.query.all()
    members = Member.query.all()
    active_issues = Transaction.query.filter_by(status='Issued').all()
    
    return render_template('reports.html', 
                         books=books,
                         members=members,
                         active_issues=active_issues)

@app.route('/maintenance')
@login_required
def maintenance():
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('user_dashboard'))
    
    return render_template('maintenance.html')

@app.route('/confirmation')
@login_required
def confirmation():
    return render_template('confirmation.html')

# API endpoints for dynamic data
@app.route('/api/books')
@login_required
def api_books():
    books = Book.query.all()
    return jsonify([{
        'serial_no': book.serial_no,
        'name': book.name,
        'author': book.author,
        'category': book.category,
        'status': book.status
    } for book in books])

@app.route('/api/members')
@login_required
def api_members():
    members = Member.query.all()
    return jsonify([{
        'membership_id': member.membership_id,
        'name': f'{member.first_name} {member.last_name}',
        'contact_number': member.contact_number,
        'status': member.status
    } for member in members])

if __name__ == '__main__':
    init_db()
    app.run(debug=True)