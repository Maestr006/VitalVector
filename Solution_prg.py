import json

# ---------------------------------
# LOAD JSON

with open("health_tips.json", "r", encoding="utf-8") as f:
    health_data = json.load(f)

# ---------------------------------
# HEALTH ADVISOR

def get_health_advice(result):

    # ---------------------------------
    # INPUTS

    condition  = result.get("condition", "Normal")
    confidence = float(result.get("confidence", 0))
    status     = result.get("status", "🟢 NORMAL")

    # ---------------------------------
    # CONFIDENCE LEVEL

    if confidence < 0.6:
        conf_level = "very_low"
    elif confidence < 0.8:
        conf_level = "medium"
    else:
        conf_level = "high"

    # ---------------------------------
    # VERY LOW CONFIDENCE

    if conf_level == "very_low":
        return {
            "condition":   condition,
            "confidence":  confidence,
            "status":      status,
            "severity":    "UNCERTAIN",
            "advice":      [],
            "actions":     [],
            "precautions": [],
            "warning":     ""
        }

    # ---------------------------------
    # NORMAL + HIGH CONFIDENCE
    # ← streak logic lives in prediction_model.py, not here

    if condition == "Normal" and conf_level == "high":
        return {
            "condition":   "Normal",
            "confidence":  confidence,
            "status":      "🟢 STABLE",
            "severity":    "STABLE",
            "advice":      ["All readings stable — no action required"],
            "actions":     ["Continue normal operation"],
            "precautions": [],
            "warning":     ""
        }

    # ---------------------------------
    # MAP CONFIDENCE → JSON LEVEL

    if conf_level == "medium":
        severity_key   = "low"
        severity_label = "MODERATE"
    else:
        severity_key   = "high"
        severity_label = "HIGH"

    # ---------------------------------
    # SAFE JSON FETCH

    data       = health_data.get(condition, health_data.get("Normal", {}))
    level_data = data.get(severity_key, {})

    advice      = level_data.get("advice",      []).copy()
    actions     = level_data.get("actions",     []).copy()
    precautions = level_data.get("precautions", []).copy()
    warning     = level_data.get("warning",     "")

    # ---------------------------------
    # DYNAMIC WARNINGS

    if condition == "Emergency" and conf_level == "high":
        warning = "🚨 CRITICAL - Immediate action required!"
    elif condition == "Hypoxia" and conf_level in ["medium", "high"]:
        warning = "⚠️ Oxygen levels abnormal — monitor immediately"

    # ---------------------------------

    return {
        "condition":    condition,
        "confidence":   confidence,
        "status":       status,
        "severity":     severity_label,
        "advice":       advice,
        "actions":      actions,
        "precautions":  precautions,
        "warning":      warning
    }