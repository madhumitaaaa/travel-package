from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)


AUTH_SERVICE_URL = "http://localhost:5002"
PACKAGE_SERVICE_URL = "http://localhost:5000"
BOOKING_SERVICE_URL = "http://localhost:5001"

@app.route("/")
def home():
    return {"message": "API Gateway is running!"}, 200

@app.route("/auth/<path:path>", methods=["GET", "POST", "PUT", "DELETE"])
def auth_proxy(path):
    method = request.method
    url = f"{AUTH_SERVICE_URL}/{path}"
    resp = requests.request(method, url, json=request.get_json(), params=request.args)
    return (resp.content, resp.status_code, resp.headers.items())


@app.route("/packages/<path:path>", methods=["GET", "POST", "PUT", "DELETE"])
@app.route("/packages", methods=["GET", "POST"])
def package_proxy(path=None):
    method = request.method
    url = f"{PACKAGE_SERVICE_URL}/packages"
    if path:
        url += f"/{path}"
    resp = requests.request(method, url, json=request.get_json(), params=request.args)
    return (resp.content, resp.status_code, resp.headers.items())

@app.route("/bookings/<path:path>", methods=["GET", "POST", "PUT", "DELETE"])
@app.route("/bookings", methods=["GET", "POST"])
def booking_proxy(path=None):
    method = request.method
    url = f"{BOOKING_SERVICE_URL}/bookings"
    if path:
        url += f"/{path}"
    resp = requests.request(method, url, json=request.get_json(), params=request.args)
    return (resp.content, resp.status_code, resp.headers.items())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003, debug=True)
