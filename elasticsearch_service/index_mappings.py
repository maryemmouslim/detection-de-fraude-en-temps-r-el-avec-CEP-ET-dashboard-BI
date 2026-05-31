TRANSACTION_MAPPING = {
    "mappings": {
        "properties": {
            "transaction_id": {"type": "keyword"},
            "user_id": {"type": "keyword"},
            "amount": {"type": "float"},
            "currency": {"type": "keyword"},
            "merchant": {"type": "keyword"},
            "country": {"type": "keyword"},
            "ip_address": {"type": "ip"},
            "timestamp": {"type": "date"},
            "success": {"type": "boolean"},
            "device_id": {"type": "keyword"},
            "card_last4": {"type": "keyword"},
        }
    }
}

ALERT_MAPPING = {
    "mappings": {
        "properties": {
            "alert_id": {"type": "keyword"},
            "transaction_id": {"type": "keyword"},
            "user_id": {"type": "keyword"},
            "amount": {"type": "float"},
            "country": {"type": "keyword"},
            "timestamp": {"type": "date"},
            "alert_timestamp": {"type": "date"},
            "rules_triggered": {"type": "keyword"},
            "ml_score": {"type": "float"},
            "risk_score": {"type": "float"},
            "action": {"type": "keyword"},
            "aggregates": {"type": "object"},
        }
    }
}