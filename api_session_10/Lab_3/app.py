
from flask import Flask, jsonify
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)

# Khởi tạo Prometheus metrics exporter
metrics = PrometheusMetrics(app)

# Endpoint kiểm tra tình trạng API
@app.route("/health", methods=["GET"])
def health():
    return "ok", 200


# Endpoint tạo đơn hàng
@app.route("/orders", methods=["POST"])
def create_order():
    return jsonify({
        "id": 42,
        "message": "Order created successfully"
    }), 201


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=8000,
        debug=False
    )
