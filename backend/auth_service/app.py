from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

db_path = os.path.join(os.path.dirname(__file__), "data", "auth.db")
os.makedirs(os.path.dirname(db_path), exist_ok=True)
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)  
with app.app_context():
    db.create_all()
    
@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Auth service running"}), 200


@app.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()
    if User.query.filter_by(username=data['username']).first():
        return jsonify({"error": "Username already exists"}), 400
    user = User(username=data['username'], password=data['password'], role="customer")
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "User registered successfully"}), 201

@app.route("/signin", methods=["POST"])
def signin():
    data = request.get_json()
    username = data['username']
    password = data['password']
    requested_role = data.get('role')  

    user = User.query.filter_by(username=username, password=password).first()
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    if user.role != requested_role:
        if user.role == "customer" and requested_role == "agent":
            return jsonify({"error": "Unauthorized role for customer"}), 403
        elif user.role == "agent" and requested_role == "customer":
            return jsonify({"error": "Invalid credentials for agent"}), 401
        else:
            return jsonify({"error": "Unauthorized access"}), 403


    return jsonify({
        "message": "Login successful",
        "role": user.role,
        "id": user.id  
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
