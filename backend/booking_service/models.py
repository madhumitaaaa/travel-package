from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    package_id = db.Column(db.Integer, nullable=False)
    customer_name = db.Column(db.String(100), nullable=False)
    user_id = db.Column(db.Integer, nullable=False)
    booking_date = db.Column(db.String(50), nullable=False)
    num_people = db.Column(db.Integer, default=1)
    start_date = db.Column(db.String(50))  
    end_date = db.Column(db.String(50))    