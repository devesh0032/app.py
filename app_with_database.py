import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# ---------- DATABASE CONFIG ----------
# Agar Render par DATABASE_URL environment variable set hai (PostgreSQL),
# to wahi use hoga. Nahi to local SQLite file use hogi.
database_url = os.environ.get("DATABASE_URL", "sqlite:///local_database.db")

# Render ka PostgreSQL URL "postgres://" se start hota hai,
# lekin SQLAlchemy ko "postgresql://" chahiye - isliye fix karte hain
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-key")

db = SQLAlchemy(app)

# ---------- MODELS (Database Tables) ----------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    author = db.relationship("User", backref="posts")


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, server_default=db.func.now())


# ---------- HOME PAGE ----------
@app.route("/")
def home():
    return render_template("index.html")


# ---------- SIGNUP ----------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        # Check karein email pehle se registered to nahi hai
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return "Yeh email pehle se registered hai!"

        new_user = User(name=name, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("signup.html")


# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            return f"Welcome, {user.name}! Login successful."
        else:
            return "Galat email ya password."

    return render_template("login.html")


# ---------- API: GET ALL USERS (testing ke liye) ----------
@app.route("/api/users")
def api_users():
    users = User.query.all()
    return jsonify([
        {"id": u.id, "name": u.name, "email": u.email}
        for u in users
    ])


# ---------- API: GET ALL PRODUCTS ----------
@app.route("/api/products")
def api_products():
    products = Product.query.all()
    return jsonify([
        {"id": p.id, "name": p.name, "price": p.price, "stock": p.stock}
        for p in products
    ])


# ---------- ADD A PRODUCT (testing ke liye) ----------
@app.route("/api/products/add", methods=["POST"])
def add_product():
    data = request.get_json()
    new_product = Product(
        name=data.get("name"),
        description=data.get("description", ""),
        price=data.get("price"),
        stock=data.get("stock", 0)
    )
    db.session.add(new_product)
    db.session.commit()
    return jsonify({"message": "Product added successfully!"})


# ---------- CREATE TABLES ON STARTUP ----------
with app.app_context():
    db.create_all()


# ---------- RUN SERVER ----------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
