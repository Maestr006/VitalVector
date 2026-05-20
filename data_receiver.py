from flask import Flask, request, jsonify
import numpy as np
import random

app = Flask(__name__)

history = {
    "hr": [],
    "spo2": []
}

def calculate_hr(ir):
    return int(ir / 1500)

def calculate_spo2(ir, red):
    if ir == 0:
        return 0
    ratio = red / ir
    spo2 = 100 - (5 * (ratio - 1))
    return max(85, min(100, int(spo2)))

def calculate_hrv(hr):
    return random.randint(20, 80)

def calculate_g(acc):
    return round(acc, 2)

def update_history(key, value):
    history[key].append(value)
    if len(history[key]) > 10:
        history[key].pop(0)

def get_mean(values):
    return np.mean(values) if values else 0

def get_variance(values):
    return np.var(values) if values else 0

def get_change(values):
    if len(values) < 2:
        return 0
    return values[-1] - values[-2]

def calculate_bp(hr, hrv, spo2, temp):
    bp = 90 + (0.4 * hr)

    if hrv < 20:
        bp += 15
    elif hrv < 40:
        bp += 5

    if hr > 110:
        bp += 10

    if spo2 < 90:
        bp += 5

    if temp > 38:
        bp += 5

    return round(bp, 2)

@app.route('/')
def home():
    return "Server is running ✅"

@app.route('/data', methods=['POST'])
def receive_data():
    data = request.json

    ir = data['ir']
    red = data['red']
    acc = data['acc']

    hr = calculate_hr(ir)
    spo2 = calculate_spo2(ir, red)
    g = calculate_g(acc)
    hrv = calculate_hrv(hr)

    temp = round(random.uniform(36.3, 37.3), 2)

    update_history("hr", hr)
    update_history("spo2", spo2)

    hr_mean = get_mean(history["hr"])
    spo2_mean = get_mean(history["spo2"])

    hr_variance = get_variance(history["hr"])
    spo2_variance = get_variance(history["spo2"])

    hr_change = get_change(history["hr"])
    spo2_change = get_change(history["spo2"])

    hr_hrv_ratio = hr / hrv if hrv != 0 else 0
    spo2_drop = 100 - spo2
    g_hr = g * hr

    bp = calculate_bp(hr, hrv, spo2, temp)

    result = {
        "hr": hr,
        "spo2": spo2,
        "g": g,
        "hrv": hrv,
        "bp": bp,
        "temp": temp,
        "hr_hrv_ratio": hr_hrv_ratio,
        "spo2_drop": spo2_drop,
        "g_hr": g_hr,
        "hr_mean": hr_mean,
        "spo2_mean": spo2_mean,
        "hr_change": hr_change,
        "spo2_change": spo2_change,
        "hr_variance": hr_variance,
        "spo2_variance": spo2_variance
    }

    print("\n📊 PROCESSED DATA:")
    print(result)

    return jsonify(result)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
