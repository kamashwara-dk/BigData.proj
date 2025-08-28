from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from models import db, User, Product
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecommerce.db'
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- FIX: Replaced @app.before_first_request with a single-run decorator ---
def run_once(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not wrapper.has_run:
            wrapper.has_run = True
            return f(*args, **kwargs)
    wrapper.has_run = False
    return wrapper

@app.before_request
@run_once
def create_tables():
    with app.app_context():
        db.create_all()
        if not Product.query.first():
            # Add sample products
            p1 = Product(name="Laptop", description="High performance laptop", price=999.99, image="laptop.jpg")
            p2 = Product(name="Smartphone", description="Latest model smartphone", price=699.99, image="phone.jpg")
            db.session.add_all([p1, p2])
            db.session.commit()
# --- END FIX ---

@app.route('/')
def index():
    products = Product.query.all()
    return render_template('index.html', products=products)

@app.route('/product/<int:product_id>')
def product(product_id):
    prod = Product.query.get_or_404(product_id)
    return render_template('product.html', product=prod)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid credentials')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        hashed_pw = generate_password_hash(request.form['password'], method='sha256')
        new_user = User(username=request.form['username'], password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=current_user)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

if __name__ == '__main__':
    with app.app_context():
        # This ensures the tables are created at startup
        # before the first request, which is often a cleaner approach.
        db.create_all()
        if not Product.query.first():
            p1 = Product(name="Laptop", description="High performance laptop", price=999.99, image="laptop.jpg")
            p2 = Product(name="Smartphone", description="Latest model smartphone", price=699.99, image="phone.jpg")
            db.session.add_all([p1, p2])
            db.session.commit()
    app.run(debug=True)