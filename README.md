# VitalVector ✈️
### Real-Time Pilot Biometric Intelligence System

VitalVector is a machine learning-powered biometric monitoring system designed to detect and classify the cognitive and physical health states of pilots in real time. Using physiological sensor data, it identifies conditions such as fatigue, stress, hypoxia, and emergency states — enabling proactive intervention before performance is compromised.

> ⚠️ This is a personal research project. Hardware integration is currently in progress. The system is fully functional using simulated sensor feeds for testing.

---

## Features

- Real-time biometric classification using a calibrated XGBoost model
- Detects 4 conditions: **Normal**, **Fatigue**, **Stress**, **Hypoxia**, **Emergency**
- Rule-based safety override layer on top of ML predictions
- Temporal smoothing and majority-vote prediction window
- Confidence thresholding with UNCERTAIN state flagging
- STABLE streak detection for sustained normal readings
- Live data forwarding to companion Flask apps via HTTP
- AI-powered health advice via `Solution_prg` module
- Simulated sensor feed support for testing without hardware

---

## Project Structure

```
pilot monitoring system/
│
├── data/                          # Sensor data files
│   ├── dataset.csv                # Full labeled training dataset
│   ├── atc_fake_feed.csv          # Mixed condition feed (320 rows)
│   ├── atc_feed_fatigue.csv       # Normal → Fatigue test feed
│   ├── atc_feed_stress.csv        # Normal → Stress test feed
│   ├── atc_feed_hypoxia.csv       # Normal → Hypoxia test feed
│   └── atc_feed_emergency.csv     # Normal → Emergency test feed
│
├── models/                        # Saved ML model artifacts
│   ├── xgb_calibrated_model.pkl   # Trained & calibrated XGBoost model
│   └── scaler.pkl                 # Fitted StandardScaler
│
├── templates/                     # HTML templates for Flask apps
│
├── prediction_model.py            # Main real-time monitoring script
├── Solution_prg.py                # Health advice generation module
├── app.py                         # Flask dashboard app (port 5000)
├── atc_app.py                     # Flask alert app (port 5001)
├── data_receiver.py               # Data ingestion handler
├── health_tips.json               # Health advice content
└── README.md
```

---

## Model Info

| Property | Details |
|---|---|
| Algorithm | XGBoost + Sigmoid Calibration |
| Training data | `dataset.csv` (labeled biometric readings) |
| Oversampling | SMOTE (to handle class imbalance) |
| Scaling | StandardScaler |
| Classes | Normal, Fatigue, Stress, Hypoxia, Emergency |
| Confidence threshold | 0.7 |
| Prediction window | Rolling majority vote (last 5 predictions) |
| Smoothing window | Rolling mean (last 5 samples) |

### Sensor Features Used

| Feature | Description |
|---|---|
| `hr` | Heart Rate (BPM) |
| `spo2` | Blood Oxygen Saturation (%) |
| `bp` | Blood Pressure (mmHg) |
| `temp` | Body Temperature (°C) |
| `hrv` | Heart Rate Variability (ms) |
| `g` | Activity / G-force level |

### Rule-Based Safety Overrides

On top of the ML model, hard safety rules trigger regardless of confidence:

| Condition | Rule |
|---|---|
| Emergency | SpO2 < 85%, HR > 140 or < 40, BP > 180 or < 70 |
| Hypoxia | SpO2 < 90% |
| Stress | HR > 110 and HRV < 20 |
| Fatigue | HRV < 15 and G < 0.2 |

---

## Setup & Installation

### Requirements

- Python 3.10
- pip

### Install dependencies

```bash
pip install -r requirements.txt
```

### requirements.txt

```
pandas
numpy
scikit-learn
xgboost
imbalanced-learn
joblib
requests
matplotlib
flask
```

---

## Running the System

### 1. Start the Flask apps (optional — for live dashboard & alerts)

```bash
# Terminal 1
python app.py

# Terminal 2
python atc_app.py
```

### 2. Run the real-time monitor

```bash
python prediction_model.py
```

### 3. Switch test feed (optional)

To test a specific condition, edit the `FEED_FILE` line in `prediction_model.py`:

```python
FEED_FILE = os.path.join(DATA_DIR, "atc_fake_feed.csv")       # All 4 conditions (default)
FEED_FILE = os.path.join(DATA_DIR, "atc_feed_fatigue.csv")    # Normal → Fatigue
FEED_FILE = os.path.join(DATA_DIR, "atc_feed_stress.csv")     # Normal → Stress
FEED_FILE = os.path.join(DATA_DIR, "atc_feed_hypoxia.csv")    # Normal → Hypoxia
FEED_FILE = os.path.join(DATA_DIR, "atc_feed_emergency.csv")  # Normal → Emergency
```

---

## Output

Each row in the simulation prints:

```
Row   True         Predicted    Conf    Rule override             Status
-------------------------------------------------------------------------
1     Normal       Normal       0.921   —                         STABLE
...
45    Fatigue      Fatigue      0.874   Low HRV + low activity    WARNING
...
78    Emergency    Emergency    0.995   SpO2 critically low       EMERGENCY
```

---

## Roadmap

- [ ] Live hardware sensor integration (in progress)
- [ ] Replace CSV feed with real-time serial/BLE data stream
- [ ] Retrain model with real hardware data
- [ ] Mobile alert integration
- [ ] Pilot dashboard UI improvements

---

## Author

**Abhinav Manoj**
Personal project — built for research and exploration in aviation biometrics and applied ML.

---

## License

This project is for personal and academic use only.
