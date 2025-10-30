import os
from datetime import datetime

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, jsonify, session
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
try:
    import boto3
except ImportError:
    boto3 = None
from functools import wraps
from sqlalchemy import text, inspect           # <- added inspect here
from sqlalchemy.exc import OperationalError, ProgrammingError

from config import Config
from models import db, User, Book, Order

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)

# Init SQLAlchemy
db.init_app(app)

# AWS S3 client (optional for local development)
AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
AWS_DEFAULT_REGION = os.getenv('AWS_DEFAULT_REGION')
S3_BUCKET = os.getenv('S3_BUCKET')

s3 = None
if all([AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_DEFAULT_REGION, S3_BUCKET]) and boto3:
    s3 = boto3.client(
        's3',
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        region_name=AWS_DEFAULT_REGION
    )

# Ensure required folders exist locally
os.makedirs('instance', exist_ok=True)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ----------------- Helper Functions ------------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('welcome'))
        return f(*args, **kwargs)
    return decorated_function

def allowed_file(filename):
    return (
        '.' in filename and
        filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif'}
    )

# ----------------- Cart Helpers ------------------
def get_cart():
    cart = session.get('cart') or {}
    # normalize keys as strings
    session['cart'] = {str(k): v for k, v in cart.items()}
    session.modified = True
    return session['cart']

def cart_count(cart):
    return sum(int(item.get('qty', 1)) for item in cart.values())

def cart_total(cart):
    return sum(float(item.get('price', 0.0)) * int(item.get('qty', 1)) for item in cart.values())

# ----------------- Database Initialization ------------------
def init_database():
    """Initialize database with proper error handling"""
    with app.app_context():
        try:
            # Test connection first
            db.session.execute(text('SELECT 1'))
            print("DB connection successful")

            # Check what tables already exist
            inspector = inspect(db.engine)           # <- fixed
            existing_tables = inspector.get_table_names()
            print(f"Existing tables: {existing_tables}")

            # Only create tables if they don't exist
            db.create_all()
            print("Database tables verified/created successfully")

            # Check if we have any users
            user_count = User.query.count()
            print(f"Found {user_count} users in database")

            # Seed a default demo user if none exist
            if user_count == 0:
                demo_email = 'demo@example.com'
                demo_password = 'Passw0rd!'
                demo_user = User(
                    first_name='Demo',
                    last_name='User',
                    email=demo_email,
                    password=generate_password_hash(demo_password, method='pbkdf2:sha256')
                )
                db.session.add(demo_user)
                db.session.commit()
                print(f"Created demo user: {demo_email} / {demo_password}")

        except OperationalError as e:
            print(f"Database connection error: {e}")
            print("Please check your PostgreSQL connection and database existence")
        except ProgrammingError as e:
            print(f"Database programming error: {e}")
        except Exception as e:
            print(f"Unexpected error during database initialization: {e}")
            import traceback
            traceback.print_exc()

# Initialize database
init_database()

# ----------------- Routes ------------------
@app.route('/')
def welcome():
    if 'user_id' in session:
        return redirect(url_for('index'))
    return render_template('welcome.html')

@app.route('/home')
@login_required
def index():
    # Debug: Print session info
    print(f"Index route - Session user_id: {session.get('user_id')}")
    print(f"Index route - Session email: {session.get('email')}")
    print(f"Index route - Session first_name: {session.get('first_name')}")

    featured_books = (
        Book.query.filter_by(sold=False)
        .order_by(Book.created_at.desc())
        .limit(8).all()
    )
    return render_template('index.html', featured_books=featured_books)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if not all([email, password]):
            flash('Please fill in all fields', 'danger')
            return render_template('login.html')

        try:
            user = User.query.filter_by(email=email).first()

            # debug prints to see what’s going on
            print('Email from form:', email)
            print('Password from form:', password)
            print('User from DB:', user)
            if user:
                print('Stored hash:', user.password)
                print('Hash check:', check_password_hash(user.password, password))

            if user and check_password_hash(user.password, password):
                session['user_id'] = user.id
                session['email'] = user.email
                session['first_name'] = user.first_name
                flash('Login successful!', 'success')
                return redirect(url_for('index'))
            else:
                flash('Invalid email or password', 'danger')

        except Exception as e:
            print(f"Database error in login: {e}")
            flash('Login failed due to a database error. Please try again.', 'danger')

    return render_template('login.html')

@app.route('/cart')
@login_required
def cart():
    return render_template('cart.html')

@app.route('/cart/add', methods=['POST'])
@login_required
def cart_add():
    data = request.get_json(silent=True) or request.form
    book_id = str(data.get('id'))
    title = data.get('title')
    price = data.get('price')
    qty = int(data.get('qty', 1))

    if not (book_id and title and price):
        return jsonify({'ok': False, 'error': 'Missing parameters'}), 400

    cart = get_cart()
    if book_id in cart:
        cart[book_id]['qty'] = int(cart[book_id].get('qty', 1)) + qty
    else:
        cart[book_id] = {
            'id': book_id,
            'title': title,
            'price': float(price),
            'qty': qty,
        }
    session['cart'] = cart
    session.modified = True
    return jsonify({'ok': True, 'count': cart_count(cart), 'total': cart_total(cart)})

@app.route('/cart/remove', methods=['POST'])
@login_required
def cart_remove():
    data = request.get_json(silent=True) or request.form
    book_id = str(data.get('id'))
    cart = get_cart()
    if book_id in cart:
        cart.pop(book_id)
        session['cart'] = cart
        session.modified = True
    return jsonify({'ok': True, 'count': cart_count(cart), 'total': cart_total(cart)})

@app.route('/cart/clear', methods=['POST'])
@login_required
def cart_clear():
    session['cart'] = {}
    session.modified = True
    return jsonify({'ok': True, 'count': 0, 'total': 0.0})

@app.route('/cart/data')
@login_required
def cart_data():
    cart = get_cart()
    return jsonify({'ok': True, 'items': list(cart.values()), 'count': cart_count(cart), 'total': cart_total(cart)})

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('index'))

    if request.method == 'POST':
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        # Validation
        if not all([first_name, last_name, email, password, confirm_password]):
            flash('Please fill in all fields', 'danger')
            return render_template('register.html')

        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('register.html')

        try:
            # Check if user already exists
            if User.query.filter_by(email=email).first():
                flash('Email already registered', 'danger')
                return render_template('register.html')

            # Create new user
            hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
            new_user = User(
                first_name=first_name,
                last_name=last_name,
                email=email,
                password=hashed_password
            )

            db.session.add(new_user)
            db.session.commit()

            print(f"User created successfully: {new_user.id} - {new_user.email}")

            # automatically log the user in after registration
            session['user_id'] = new_user.id
            session['email'] = new_user.email
            session['first_name'] = new_user.first_name

            flash('Registration successful! Welcome to BookCycle!', 'success')
            return redirect(url_for('index'))

        except Exception as e:
            db.session.rollback()
            print(f"Database error in register: {e}")
            flash('Registration failed due to a database error. Please try again.', 'danger')
            return render_template('register.html')

    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('welcome'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']

    user_books = Book.query.filter_by(user_id=user_id).order_by(Book.created_at.desc()).all()
    purchases = Order.query.filter_by(buyer_id=user_id).all()
    sales = Order.query.filter_by(seller_id=user_id).all()

    return render_template(
        'dashboard.html',
        books=user_books,
        purchases=purchases,
        sales=sales
    )
@app.route('/sell', methods=['GET', 'POST'])
def sell():
    if request.method == 'POST':
        title = request.form['title']
        category = request.form['category']
        condition = request.form['condition']
        price = request.form['price']

        # create Book object without photo
        new_book = Book(
            title=title,
            category=category,
            condition=condition,
            price=price,
            author='Unknown',  # optional if you have no author field in form
            user_id=session['user_id']
        )

        db.session.add(new_book)
        db.session.commit()

        flash('Your book has been listed successfully!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('sell.html')



@app.route('/test-db')
def test_db():
    try:
        user_count = User.query.count()
        return f"Database connected! User count: {user_count}"
    except Exception as e:
        return f"Database error: {str(e)}"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
