
import os
from functools import wraps
from datetime import datetime, timedelta, timezone

import jwt
from flask import Flask, request, jsonify, g
from flask_talisman import Talisman
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address


app = Flask(__name__)

# Read secrets from environment variables
JWT_SECRET = os.environ["JWT_SECRET"]
DB_URL = os.environ["DATABASE_URL"]

# HTTPS is enabled by default.
# Set FORCE_HTTPS=false only for local HTTP testing.
FORCE_HTTPS = os.getenv("FORCE_HTTPS", "true").lower() == "true"

app.config["DEBUG"] = False



# SECURITY HEADERS
FORCE_HTTPS = os.getenv("FORCE_HTTPS", "true").lower() == "true"

Talisman(
    app,
    force_https=FORCE_HTTPS,
    strict_transport_security=True,
    content_security_policy={"default-src": "'none'"}
)

# RATE LIMITING WITH REDIS
def client_key():
    """
    Identify the client by JWT subject when the token is valid.
    Otherwise, identify the client by IP address.
    """

    authorization = request.headers.get("Authorization", "")

    if authorization.startswith("Bearer "):
        try:
            claims = jwt.decode(
                authorization[7:],
                JWT_SECRET,
                algorithms=["HS256"],
                options={"require": ["sub", "exp"]}
            )

            subject = claims["sub"]

            if isinstance(subject, str):
                return "u:" + subject

        except (jwt.PyJWTError, KeyError):
            pass

    return "ip:" + get_remote_address()


limiter = Limiter(
    key_func=client_key,
    app=app,
    storage_uri=os.getenv(
        "RATELIMIT_STORAGE_URI",
        "redis://127.0.0.1:6379"
    )
)

# JWT AUTHENTICATION
def jwt_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):

        authorization = request.headers.get("Authorization", "")

        # Check whether the Authorization header exists
        if not authorization.startswith("Bearer "):
            return jsonify(err="missing token"), 401

        token = authorization[7:]

        try:
            # Verify JWT signature, expiration and required claims
            g.user = jwt.decode(
                token,
                JWT_SECRET,
                algorithms=["HS256"],
                options={"require": ["sub", "exp"]}
            )

        except jwt.PyJWTError:
            return jsonify(err="invalid token"), 401

        return f(*args, **kwargs)

    return wrapper

# PROTECTED API ENDPOINT
@app.post("/items")
@limiter.limit("10/minute")
@jwt_required
def create_item():


    body = request.get_json(silent=True)

    # Validate JSON body
    name = body.get("name") if isinstance(body, dict) else None

    if not isinstance(name, str) or not 1 <= len(name) <= 64:
        return jsonify(err="invalid name"), 400

    # Demo response: replace fake ID with a real database operation
    return jsonify(
        id=42,
        name=name
    ), 201

# BASIC ROUTES
@app.get("/")
def home():
    return jsonify(
        message="Secure Flask API is running"
    ), 200


@app.get("/healthz")
def health():
    return jsonify(
        status="ok"
    ), 200

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
