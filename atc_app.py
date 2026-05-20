from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# ---------------------------------
# GLOBAL STORAGE

latest_data = {
    "hr": 0,
    "spo2": 0,
    "temp": 0,
    "bp": 0,
    "hrv": 0,
    "g": 0,
    "stress": 0,   # ✅ ADDED (for consistency)
    "condition": "Waiting...",
    "confidence": 0
}

# (Optional) history if needed later
history = []

# ---------------------------------
# SAFE CONVERSION FUNCTION 

def safe_float(value):
    try:
        return float(value)
    except:
        return 0.0

# ---------------------------------
# HOME PAGE

@app.route("/")
def home():
    return render_template("atc_index.html")

# ---------------------------------
# RECEIVE DATA FROM MODEL

@app.route("/receive_alert", methods=["POST"])
def receive_alert():
    global latest_data, history

    data = request.json or {}   # ✅ already safe

    # Store latest values safely + type conversion
    latest_data["hr"] = safe_float(data.get("hr", 0))
    latest_data["spo2"] = safe_float(data.get("spo2", 0))
    latest_data["temp"] = safe_float(data.get("temp", 0))
    latest_data["bp"] = safe_float(data.get("bp", 0))
    latest_data["hrv"] = safe_float(data.get("hrv", 0))
    latest_data["g"] = safe_float(data.get("g", 0))
    latest_data["stress"] = safe_float(data.get("stress", 0))  # ✅ NEW
    latest_data["condition"] = data.get("condition", "Normal")
    latest_data["confidence"] = safe_float(data.get("confidence", 0))

    # Save history (for future use if needed)
    history.append(latest_data.copy())

    # Limit history size
    if len(history) > 50:
        history.pop(0)

    return {"status": "received"}

# ---------------------------------
# SEND DATA TO FRONTEND

@app.route("/get_data")
def get_data():
    return jsonify(latest_data)

# ---------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5001)
