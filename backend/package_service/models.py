from flask_sqlalchemy import SQLAlchemy
import json
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    avatar_url = db.Column(db.String(200), nullable=True)

    ratings = db.relationship('PackageRating', backref='user', lazy=True)

class Package(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    destination = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    duration = db.Column(db.Integer)
    price = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(10), default='INR')
    available_slots = db.Column(db.Integer, default=10)
    rating = db.Column(db.Float, default=0.0)
    image_url = db.Column(db.String(200))
    images = db.Column(db.Text)
    includes = db.Column(db.Text)
    excludes = db.Column(db.Text)

    ratings = db.relationship('PackageRating', backref='package', lazy=True)

    def to_dict(self):
        avg_rating = self.rating
        if self.ratings:
            avg_rating = sum(r.rate for r in self.ratings) / len(self.ratings)
        return {
            "id": self.id,
            "name": self.name,
            "destination": self.destination,
            "description": self.description,
            "duration": self.duration,
            "price": self.price,
            "currency": self.currency,
            "available_slots": self.available_slots,
            "rating": round(avg_rating, 1),
            "image_url": self.image_url,
            "images": json.loads(self.images) if self.images else [self.image_url],
            "includes": json.loads(self.includes) if self.includes else [],
            "excludes": json.loads(self.excludes) if self.excludes else []
        }

class PackageRating(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    package_id = db.Column(db.Integer, db.ForeignKey('package.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rate = db.Column(db.Float, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
