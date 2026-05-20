import os
import pandas as pd
import matplotlib.pyplot as plt
import time
import numpy as np
from collections import deque, Counter
import requests
import joblib

from sklearn.preprocessing import LabelEncoder

from Solution_prg import get_health_advice

# ---------------------------------
# PATHS

DATA_DIR   = "data"
MODELS_DIR = "models"

DATASET_PATH = os.path.join(DATA_DIR,   "dataset.csv")
FEED_FILE    = os.path.join(DATA_DIR,   "atc_fake_feed.csv")
MODEL_PATH   = os.path.join(MODELS_DIR, "xgb_calibrated_model.pkl")
SCALER_PATH  = os.path.join(MODELS_DIR, "scaler.pkl")

# Switch FEED_FILE to test a specific condition:
#   os.path.join(DATA_DIR, "atc_fake_feed.csv")      → all 4 conditions (320 rows)
#   os.path.join(DATA_DIR, "atc_feed_fatigue.csv")   → Normal → Fatigue
#   os.path.join(DATA_DIR, "atc_feed_stress.csv")    → Normal → Stress
#   os.path.join(DATA_DIR, "atc_feed_hypoxia.csv")   → Normal → Hypoxia
#   os.path.join(DATA_DIR, "atc_feed_emergency.csv") → Normal → Emergency

# ---------------------------------
# LOAD DATASET
# ← used to get CLASSES (label names) for prediction mapping

data = pd.read_csv(DATASET_PATH)

X = data.drop("label", axis=1)
y = data["label"]

le = LabelEncoder()
y = le.fit_transform(y)
CLASSES = le.classes_

# ---------------------------------
# LOAD MODEL & SCALER

model  = joblib.load(MODEL_PATH)
scaler = joblib.load(SCALER_PATH)
print("Model and scaler loaded.")

# ---------------------------------
# INPUT VALIDATION

def validate_input(hr, spo2, temp):
    return (40 <= hr <= 200) and (70 <= spo2 <= 100) and (35 <= temp <= 42)

# ---------------------------------
# SMOOTHING

smooth_window = deque(maxlen=5)

def smooth_data(sample):
    smooth_window.append(sample)
    return np.mean(smooth_window, axis=0)

# ---------------------------------
# CONFIDENCE THRESHOLD

CONF_THRESHOLD = 0.7

# ---------------------------------
# TEMPORAL PREDICTION

pred_window = deque(maxlen=5)

def get_final_prediction(pred):
    pred_window.append(pred)
    return Counter(pred_window).most_common(1)[0][0]

# ---------------------------------
# RULE-BASED OVERRIDE

def apply_safety_rules(raw, predicted_condition):
    hr, spo2, bp, temp, hrv, g, *_ = raw

    if spo2 < 85:
        return "Emergency", "SpO2 critically low"
    if hr > 140 or hr < 40:
        return "Emergency", "Heart rate critical"
    if bp > 180 or bp < 70:
        return "Emergency", "Blood pressure critical"
    if spo2 < 90:
        return "Hypoxia", "Low oxygen detected"
    if hr > 110 and hrv < 20:
        return "Stress", "High HR + low HRV"
    if hrv < 15 and g < 0.2:
        return "Fatigue", "Low HRV + low activity"

    return predicted_condition, None

# ---------------------------------
# STRESS CALCULATION

def calculate_stress(hr, hrv):
    stress = (hr / (hrv + 1)) * 10
    return min(round(stress, 2), 100)

# ---------------------------------
# SEND TO APPS

def send_data_to_apps(raw, condition, confidence):
    hr, spo2, bp, temp, hrv, g = (float(raw[0]), float(raw[1]),
                                   float(raw[2]), float(raw[3]),
                                   float(raw[4]), float(raw[5]))
    stress = calculate_stress(hr, hrv)

    payload = {
        "hr": hr, "spo2": spo2, "bp": bp, "temp": temp,
        "hrv": hrv, "g": g, "stress": stress,
        "condition": condition, "confidence": confidence
    }

    try:
        requests.post("http://127.0.0.1:5000/receive_data",  json=payload, timeout=1)
        requests.post("http://127.0.0.1:5001/receive_alert", json=payload, timeout=1)
    except Exception:
        print("Could not send data to apps — is the Flask server running?")

# ---------------------------------
# REAL-TIME SIMULATION

feed        = pd.read_csv(FEED_FILE)
feed_labels = feed["label"]
feed_X      = feed.drop("label", axis=1)

# Reset windows for clean simulation
smooth_window.clear()
pred_window.clear()
normal_streak = 0

print("\n--- REAL TIME MONITORING STARTED ---")
print(f"Feed file : {FEED_FILE}  ({len(feed_X)} rows)\n")
print(f"{'Row':<5} {'True':<12} {'Predicted':<12} {'Conf':>6}  {'Rule override':<25} Status")
print("-" * 75)

for i in range(len(feed_X)):

    raw        = feed_X.iloc[i].values
    true_label = feed_labels.iloc[i]

    hr, spo2, bp, temp, hrv, g, *_ = raw

    if not validate_input(hr, spo2, temp):
        print(f"{i+1:<5} {'INVALID':<12} {'SKIPPED':<12}  —")
        continue

    smoothed = smooth_data(raw)

    sample_df     = pd.DataFrame([smoothed], columns=feed_X.columns)
    sample_scaled = scaler.transform(sample_df)

    prob       = model.predict_proba(sample_scaled)[0]
    pred_class = np.argmax(prob)
    confidence = float(np.max(prob))

    final_class = get_final_prediction(pred_class)
    condition   = CLASSES[final_class]

    condition, rule_reason = apply_safety_rules(raw, condition)

    if condition == "Normal" and confidence >= 0.8:
        normal_streak += 1
    else:
        normal_streak = 0

    if normal_streak >= 5:
        status = "STABLE"
    elif confidence < CONF_THRESHOLD:
        status = "UNCERTAIN"
    elif condition == "Emergency":
        status = "EMERGENCY"
    elif condition in ["Stress", "Hypoxia"]:
        status = "HIGH RISK"
    elif condition == "Fatigue":
        status = "WARNING"
    else:
        status = "NORMAL"

    rule_str = rule_reason if rule_reason else "—"

    print(f"{i+1:<5} {true_label:<12} {condition:<12} {confidence:>6.3f}  {rule_str:<25} {status}")

    result = {
        "condition":     condition,
        "confidence":    round(confidence, 3),
        "status":        status,
        "probabilities": prob.tolist()
    }

    response = get_health_advice(result)

    send_data_to_apps(raw, response["condition"], response["confidence"])

    time.sleep(1)

print("\n--- SIMULATION COMPLETE ---")