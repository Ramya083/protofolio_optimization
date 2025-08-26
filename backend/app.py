from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # allow frontend to connect

@app.route("/")
def home():
    return jsonify({"message": "Hello from Flask backend!"})

@app.route("/api/portfolio", methods=["POST"])
def portfolio():
    data = request.json
    tickers = data.get("tickers", [])
    investment = data.get("investment", 0)
    risk = data.get("risk", "Medium")
    qaoa_depth = data.get("qaoaDepth", 3)
    iterations = data.get("iterations", 100)
    start_date = data.get("startDate")
    end_date = data.get("endDate")

    # 🔹 TODO: Replace with real QAOA optimization
    optimized = ["AAPL", "MSFT"]  

    return jsonify({
        "status": "success",
        "tickers": tickers,
        "investment": investment,
        "risk": risk,
        "qaoa_depth": qaoa_depth,
        "iterations": iterations,
        "start_date": start_date,
        "end_date": end_date,
        "optimized_portfolio": optimized
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
