import numpy as np
import pandas as pd
import joblib
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score

DATASET_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "creditcard.csv")

def train():
    print("[ML] Chargement du dataset...")
    df = pd.read_csv(DATASET_PATH)
    print(f"[ML] {len(df)} lignes | {df['Class'].sum()} fraudes ({df['Class'].mean()*100:.3f}%)")

    feature_cols = ["Amount"] + [f"V{i}" for i in range(1, 29)]
    X = df[feature_cols].values
    y = df["Class"].values

    # Normaliser Amount
    scaler = StandardScaler()
    X[:, 0] = scaler.fit_transform(X[:, 0].reshape(-1, 1)).flatten()

    # Split train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Gérer le déséquilibre : class_weight=balanced
    print("[ML] Entraînement Random Forest supervisé...")
    model = RandomForestClassifier(
        n_estimators=100,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
        max_depth=20,
    )
    model.fit(X_train, y_train)

    # Évaluation
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, y_proba)

    print("\n[ML] === RÉSULTATS ===")
    print(classification_report(y_test, y_pred, target_names=["Normal", "Fraude"]))
    print(f"[ML] AUC-ROC : {auc:.4f}")

    os.makedirs("models", exist_ok=True)
    joblib.dump(model, "models/isolation_forest.pkl")  # même nom pour pas changer ml_model.py
    joblib.dump(scaler, "models/scaler.pkl")
    print("\n[OK] Modèle sauvegardé : models/isolation_forest.pkl")

if __name__ == "__main__":
    train()