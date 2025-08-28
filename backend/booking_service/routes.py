from flask import Flask, jsonify, request
from models import db, Booking
from flask_cors import CORS
import requests
import os
from datetime import datetime, timedelta

PACKAGE_SERVICE_URL = "http://package_service:5000/packages"

def create_app():
    app = Flask(__name__)
    CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)

    
    db_folder = os.path.join(os.path.dirname(__file__), "data")
    os.makedirs(db_folder, exist_ok=True)
    db_path = os.path.join(db_folder, "booking.db")
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.route("/")
    def home():
        return {"message": "Booking Service is running!"}, 200


    @app.route("/bookings", methods=["GET"])
    def get_bookings():
        user_id = request.args.get("user_id")
        customer_name = request.args.get("customer_name")

        query = Booking.query
        if user_id:
            query = query.filter_by(user_id=int(user_id))
        if customer_name:
            query = query.filter(Booking.customer_name.ilike(f"%{customer_name}%"))

        bookings = query.all()
        return jsonify([{
            "id": b.id,
            "package_id": b.package_id,
            "user_id": b.user_id,
            "customer_name": b.customer_name,
            "booking_date": b.booking_date,
            "num_people": b.num_people,
            "start_date": b.start_date,
            "end_date": b.end_date
        } for b in bookings])

    @app.route('/bookings/<int:user_id>', methods=['GET'])
    def get_customer_bookings(user_id):
        bookings = Booking.query.filter_by(user_id=user_id).all()
        return jsonify([{
            "id": b.id,
            "package_id": b.package_id,
            "user_id": b.user_id,
            "customer_name": b.customer_name,
            "booking_date": b.booking_date,
            "num_people": b.num_people,
            "start_date": b.start_date,
            "end_date": b.end_date
        } for b in bookings])

    
    @app.route("/bookings", methods=["POST"])
    def create_booking():
        data = request.get_json()
        package_id = data['package_id']
        user_id = data.get('user_id')
        customer_name = data['customer_name']
        num_people = data.get('num_people', 1)
        start_date_str = data.get("start_date")

        try:
            resp = requests.get(f"{PACKAGE_SERVICE_URL}/{package_id}")
            if resp.status_code != 200:
                return jsonify({"error": "Package not found"}), 404
            package = resp.json()
        except:
            return jsonify({"error": "Package Service not reachable"}), 500

        if package.get('available_slots', 0) < num_people:
            return jsonify({"error": f"Only {package.get('available_slots', 0)} slots available"}), 400

        if start_date_str:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
            duration = package.get('duration', 1)
            end_date = start_date + timedelta(days=duration - 1)
            end_date_str = end_date.strftime("%Y-%m-%d")
        else:
            end_date_str = None

        booking = Booking(
            package_id=package_id,
            user_id=user_id,
            customer_name=customer_name,
            booking_date=datetime.now().strftime("%Y-%m-%d"),
            num_people=num_people,
            start_date=start_date_str,
            end_date=end_date_str
        )
        db.session.add(booking)
        db.session.commit()

        try:
            updated_slots = package.get('available_slots', 0) - num_people
            requests.put(f"{PACKAGE_SERVICE_URL}/{package_id}", json={"available_slots": updated_slots})
        except:
            pass

        return jsonify({
            "message": "Booking successful",
            "booking": {
                "id": booking.id,
                "package_id": booking.package_id,
                "user_id": booking.user_id,
                "customer_name": booking.customer_name,
                "booking_date": booking.booking_date,
                "num_people": booking.num_people,
                "start_date": booking.start_date,
                "end_date": booking.end_date
            }
        }), 201

    @app.route("/bookings/<int:id>", methods=["PUT"])
    def update_booking(id):
        booking = Booking.query.get_or_404(id)
        data = request.get_json()
        booking.customer_name = data.get("customer_name", booking.customer_name)
        booking.num_people = data.get("num_people", booking.num_people)
        booking.package_id = data.get("package_id", booking.package_id)

        if "start_date" in data:
            start_date = datetime.strptime(data["start_date"], "%Y-%m-%d")
            try:
                pkg_resp = requests.get(f"{PACKAGE_SERVICE_URL}/{booking.package_id}")
                duration = pkg_resp.json().get('duration', 1) if pkg_resp.status_code == 200 else 1
            except:
                duration = 1
            end_date = start_date + timedelta(days=duration - 1)
            booking.start_date = data["start_date"]
            booking.end_date = end_date.strftime("%Y-%m-%d")

        db.session.commit()
        return jsonify({"message": "Booking updated successfully"}), 200

    @app.route('/bookings/<int:id>', methods=['DELETE'])
    def delete_booking(id):
        booking = Booking.query.get(id)
        if not booking:
            return jsonify({"error": "Booking not found"}), 404
        db.session.delete(booking)
        db.session.commit()
        return jsonify({"message": "Booking deleted successfully"}), 200

    @app.route("/agent/bookings", methods=["GET"])
    def agent_bookings():
        bookings = Booking.query.all()
        output = []
        for b in bookings:
            try:
                pkg_resp = requests.get(f"{PACKAGE_SERVICE_URL}/{b.package_id}")
                package = pkg_resp.json() if pkg_resp.status_code == 200 else {"name": "Unknown"}
            except:
                package = {"name": "Unknown"}
            output.append({
                "booking_id": b.id,
                "package_name": package.get('name', 'Unknown'),
                "customer_name": b.customer_name,
                "num_people": b.num_people,
                "booking_date": b.booking_date,
                "start_date": b.start_date,
                "end_date": b.end_date
            })
        return jsonify(output), 200

    return app
