import uuid
from datetime import datetime
from typing import Dict, Any
from redis_service.sliding_aggregates import record_transaction, get_aggregates
from flink_job.cep_rules import evaluate_rules
from flink_job.ml_model import predict_anomaly_score, load_model
from elasticsearch_service.es_client import get_es_client
from elasticsearch.helpers import bulk

es = get_es_client()

# Pré-charger le modèle au démarrage
load_model()

# Buffer pour écriture ES en batch (évite 1 requête par transaction)
_tx_buffer = []
_alert_buffer = []
BUFFER_SIZE = 20

def flush_buffers(force=False):
    global _tx_buffer, _alert_buffer
    if len(_tx_buffer) >= BUFFER_SIZE or force:
        if _tx_buffer:
            try:
                bulk(es, _tx_buffer)
            except Exception as e:
                print(f"[ES] Erreur bulk transactions: {e}")
            _tx_buffer = []
    if len(_alert_buffer) >= BUFFER_SIZE or force:
        if _alert_buffer:
            try:
                bulk(es, _alert_buffer)
            except Exception as e:
                print(f"[ES] Erreur bulk alertes: {e}")
            _alert_buffer = []

def process_transaction(tx: Dict[str, Any]) -> Dict[str, Any] | None:
    global _tx_buffer, _alert_buffer

    user_id = tx["user_id"]
    amount = tx["amount"]
    country = tx["country"]
    success = tx.get("success", True)

    # 1. Redis agrégats
    record_transaction(user_id, amount, country, success)
    aggregates = get_aggregates(user_id)

    # 2. Buffer transaction (pas d'écriture ES immédiate)
    _tx_buffer.append({
        "_index": "transactions",
        "_id": tx["transaction_id"],
        "_source": tx
    })

    # 3. Règles CEP
    alert_result = evaluate_rules(tx, aggregates)

    # 4. ML score
    ml_score = predict_anomaly_score(tx, aggregates)

    # 5. Score final hybride
    final_risk = round(alert_result.risk_score * 0.7 + ml_score * 0.3, 4)

    if final_risk >= 0.7:
        action = "BLOCK"
    elif final_risk >= 0.4:
        action = "REVIEW"
    else:
        action = "ALLOW"

    alert = None
    if alert_result.rules_triggered or final_risk > 0.4:
        alert = {
            "alert_id": str(uuid.uuid4()),
            "transaction_id": tx["transaction_id"],
            "user_id": user_id,
            "amount": amount,
            "country": country,
            "timestamp": tx["timestamp"],
            "alert_timestamp": datetime.utcnow().isoformat() + "Z",
            "rules_triggered": alert_result.rules_triggered,
            "ml_score": ml_score,
            "risk_score": final_risk,
            "action": action,
            "aggregates": aggregates,
        }
        _alert_buffer.append({
            "_index": "fraud_alerts",
            "_source": alert
        })

    # Flush buffer tous les 20 messages
    flush_buffers()

    return alert