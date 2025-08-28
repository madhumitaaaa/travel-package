from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, Package, PackageRating, User
import json
import os
from datetime import datetime

def create_app():
    app = Flask(__name__)
    db_path = os.path.join(os.path.dirname(__file__), "data", "packages.db")
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)
    CORS(app)
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    with app.app_context():
        db.create_all()

    @app.route("/")
    def home():
        return {"message": "Package Service is running!"}, 200


    @app.route("/packages", methods=["GET"])
    def get_packages():
        packages = Package.query.all()
        return jsonify([pkg.to_dict() for pkg in packages])

    @app.route("/packages/<int:id>", methods=["GET"])
    def get_package(id):
        pkg = Package.query.get_or_404(id)
        return jsonify(pkg.to_dict())

    @app.route("/packages", methods=["POST"])
    def add_package():
        data = request.get_json()
        pkg = Package(
            name=data['name'],
            destination=data['destination'],
            description=data.get('description'),
            duration=data.get('duration'),
            price=data['price'],
            currency=data.get('currency', 'INR'),
            available_slots=data.get('available_slots', 10),
            rating=data.get('rating', 0.0),
            image_url=data.get('image_url'),
            images=json.dumps(data.get('images', [data.get('image_url')])),
            includes=json.dumps(data.get('includes', [])),
            excludes=json.dumps(data.get('excludes', []))
        )
        db.session.add(pkg)
        db.session.commit()
        return jsonify(pkg.to_dict()), 201

    @app.route("/packages/<int:id>", methods=["PUT"])
    def update_package(id):
        pkg = Package.query.get_or_404(id)
        data = request.get_json()
        pkg.name = data.get('name', pkg.name)
        pkg.destination = data.get('destination', pkg.destination)
        pkg.description = data.get('description', pkg.description)
        pkg.duration = data.get('duration', pkg.duration)
        pkg.price = data.get('price', pkg.price)
        pkg.currency = data.get('currency', pkg.currency)
        pkg.available_slots = data.get('available_slots', pkg.available_slots)
        pkg.rating = data.get('rating', pkg.rating)
        pkg.image_url = data.get('image_url', pkg.image_url)
        pkg.images = json.dumps(data.get('images', json.loads(pkg.images) if pkg.images else [pkg.image_url]))
        pkg.includes = json.dumps(data.get('includes', json.loads(pkg.includes) if pkg.includes else []))
        pkg.excludes = json.dumps(data.get('excludes', json.loads(pkg.excludes) if pkg.excludes else []))
        db.session.commit()
        return jsonify(pkg.to_dict()), 200

    @app.route("/packages/<int:id>", methods=["DELETE"])
    def delete_package(id):
        pkg = Package.query.get_or_404(id)
        db.session.delete(pkg)
        db.session.commit()
        return jsonify({"message": "Package deleted"}), 200

    @app.route("/packages/<int:id>/ratings", methods=["GET"])
    def get_package_ratings(id):
        pkg = Package.query.get_or_404(id)
        ratings = [{
            "id": r.id,
            "rate": r.rate,
            "comment": r.comment,
            "user": r.user.username,
            "avatar": r.user.avatar_url or "default-avatar.png",
            "timestamp": r.timestamp.strftime("%Y-%m-%d")
        } for r in pkg.ratings]
        return jsonify(ratings)

    @app.route("/packages/<int:id>/ratings/public", methods=["GET"])
    def get_public_package_ratings(id):
        """
        Previous/public ratings for home page (no login required)
        """
        pkg = Package.query.get_or_404(id)
        ratings = [{
            "id": r.id,
            "rate": r.rate,
            "comment": r.comment,
            "user": r.user.username,
            "avatar": r.user.avatar_url or "default-avatar.png",
            "timestamp": r.timestamp.strftime("%Y-%m-%d")
        } for r in pkg.ratings]
        return jsonify(ratings)

    @app.route("/packages/<int:id>/ratings", methods=["POST"])
    def add_package_rating(id):
        pkg = Package.query.get_or_404(id)
        data = request.get_json()

        user_id = data.get("user_id")  
        if not user_id:
            return jsonify({"error": "User must be logged in"}), 401

        rating = PackageRating(
            package_id=pkg.id,
            user_id=user_id,
            rate=data['rate'],
            comment=data.get('comment', '')
        )
        db.session.add(rating)
        db.session.commit()

        ratings = pkg.ratings
        pkg.rating = sum(r.rate for r in ratings) / len(ratings)
        db.session.commit()

        return jsonify({"message": "Rating added successfully"}), 201

    return app
