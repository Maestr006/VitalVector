from flask import Flask, render_template, jsonify, request
from Solution_prg import get_health_advice

app = Flask(__name__)

# ---------------------------------
# SAFE CONVERSION

def safe_float(value):
    try:
        return float(value)
    except:
        return 0.0

# ---------------------------------
# GLOBAL STORAGE

latest_data = {
    "hr":         0,
    "spo2":       0,
    "bp":         0,
    "temp":       0,
    "stress":     0,
    "hrv":        0,
    "g":          0,
    "condition":  "Waiting...",
    "confidence": 0
}

# ---------------------------------
# RECEIVE DATA FROM MODEL

@app.route("/receive_data", methods=["POST"])
def receive_data():
    global latest_data

    data = request.json or {}

    latest_data["hr"]         = safe_float(data.get("hr",         0))
    latest_data["spo2"]       = safe_float(data.get("spo2",       0))
    latest_data["bp"]         = safe_float(data.get("bp",         0))
    latest_data["temp"]       = safe_float(data.get("temp",       0))
    latest_data["stress"]     = safe_float(data.get("stress",     0))
    latest_data["hrv"]        = safe_float(data.get("hrv",        0))
    latest_data["g"]          = safe_float(data.get("g",          0))
    latest_data["condition"]  = data.get("condition",  "Normal")
    latest_data["confidence"] = safe_float(data.get("confidence", 0))

    return {"status": "received"}

# ---------------------------------
# HOME PAGE

@app.route("/")
def home():
    return render_template("index.html")

# ---------------------------------
# SEND DATA TO FRONTEND

@app.route("/data")
def data():

    if latest_data["condition"] == "Waiting...":
        return jsonify({
            "vitals":      latest_data,
            "condition":   "Waiting...",
            "confidence":  0,
            "status":      "Waiting for data...",
            "warning":     "",
            "advice":      [],
            "actions":     [],
            "precautions": []
        })

    # ---------------------------------
    # STATUS LOGIC

    if latest_data["confidence"] < 0.7:
        status = "⚠️ UNCERTAIN"
    elif latest_data["condition"] == "Emergency":
        status = "🔴 EMERGENCY"
    elif latest_data["condition"] in ["Stress", "Hypoxia"]:
        status = "🟠 HIGH RISK"
    elif latest_data["condition"] == "Fatigue":
        status = "🟡 WARNING"
    else:
        status = "🟢 NORMAL"

    # ---------------------------------
    # ADVICE

    result = {
        "condition":  latest_data["condition"],
        "confidence": latest_data["confidence"],
        "status":     status
    }

    response = get_health_advice(result)

    # ---------------------------------
    # RETURN

    return jsonify({
        "vitals": {
            "hr":     latest_data["hr"],
            "spo2":   latest_data["spo2"],
            "bp":     latest_data["bp"],
            "temp":   latest_data["temp"],
            "stress": latest_data["stress"],
            "hrv":    latest_data["hrv"],
            "g":      latest_data["g"]
        },
        "condition":   response["condition"],
        "confidence":  response["confidence"],
        "status":      response["status"],
        "warning":     response["warning"],
        "advice":      response["advice"],
        "actions":     response["actions"],
        "precautions": response["precautions"]
    })

# ---------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5000)