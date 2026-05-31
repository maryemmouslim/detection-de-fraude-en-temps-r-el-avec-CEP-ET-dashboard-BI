import numpy as np
import joblib
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE, "models", "isolation_forest.pkl")
SCALER_PATH = os.path.join(BASE, "models", "scaler.pkl")

_model = None
_scaler = None

def load_model():
    global _model, _scaler
    if _model is None and os.path.exists(MODEL_PATH):
        _model = joblib.load(MODEL_PATH)
        _scaler = joblib.load(SCALER_PATH) if os.path.exists(SCALER_PATH) else None
    return _model

def predict_anomaly_score(tx: dict, aggregates: dict) -> float:
    model = load_model()
    if model is None:
        return 0.0

    amount = tx.get("amount", 0)
    if _scaler:
        amount_scaled = float(_scaler.transform([[amount]])[0][0])
    else:
        amount_scaled = amount

    v_features = [tx.get(f"v{i}", tx.get(f"V{i}", 0)) for i in range(1, 29)]
    features = np.array([[amount_scaled] + v_features])

    # predict_proba retourne [prob_normal, prob_fraude]
    if hasattr(model, "predict_proba"):
        score = model.predict_proba(features)[0][1]
    else:
        raw = model.decision_function(features)[0]
        score = 1 - (raw - (-0.5)) / (0.5 - (-0.5))

    return round(float(np.clip(score, 0, 1)), 4)