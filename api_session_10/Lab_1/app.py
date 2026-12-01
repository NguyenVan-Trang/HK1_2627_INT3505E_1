
from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/healthz", methods=["GET"])
def healthz():
    return jsonify({
        "status": "healthy",
        "message": "Flask API is running"
    }), 200


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Welcome to Flask CI/CD API"
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
