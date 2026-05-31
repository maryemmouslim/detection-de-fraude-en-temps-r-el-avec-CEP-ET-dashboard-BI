from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class AlertResult:
    rules_triggered: List[str]
    risk_score: float
    action: str  # BLOCK, REVIEW, ALLOW

BLOCKED_COUNTRIES = {"RU", "CN", "NG", "KP", "IR"}
HIGH_RISK_COUNTRIES = {"BR", "UA", "VN"}

def evaluate_rules(tx: Dict[str, Any], aggregates: Dict[str, Any]) -> AlertResult:
    rules = []
    risk = 0.0

    # R1 - Montant élevé
    if tx["amount"] > 1000:
        rules.append("HIGH_AMOUNT")
        risk += 0.3

    # R2 - Montant très élevé
    if tx["amount"] > 5000:
        rules.append("VERY_HIGH_AMOUNT")
        risk += 0.4

    # R3 - Pays bloqué
    if tx["country"] in BLOCKED_COUNTRIES:
        rules.append("BLOCKED_COUNTRY")
        risk += 0.5

    # R4 - Pays à risque
    if tx["country"] in HIGH_RISK_COUNTRIES:
        rules.append("HIGH_RISK_COUNTRY")
        risk += 0.2

    # R5 - Vélocité : trop de transactions en 1 min
    if aggregates.get("count_1m", 0) > 5:
        rules.append("HIGH_VELOCITY_1M")
        risk += 0.4

    # R6 - Vélocité en 5 min
    if aggregates.get("count_5m", 0) > 15:
        rules.append("HIGH_VELOCITY_5M")
        risk += 0.3

    # R7 - Montant moyen anormal sur 1h
    avg_1h = aggregates.get("avg_amount_1h", 0)
    if avg_1h > 0 and tx["amount"] > avg_1h * 5:
        rules.append("AMOUNT_SPIKE")
        risk += 0.35

    # R8 - Multi-pays sur 5 min (impossible géographiquement)
    if aggregates.get("countries_5m", 0) >= 3:
        rules.append("GEO_IMPOSSIBILITY")
        risk += 0.6

    # R9 - Taux d'échec élevé
    if aggregates.get("fail_ratio_1h", 0) > 0.5:
        rules.append("HIGH_FAIL_RATIO")
        risk += 0.25

    # R10 - Absence pattern : aucune transaction depuis >30 jours puis montant > 500
    if aggregates.get("count_1h", 0) == 0 and tx["amount"] > 500:
        rules.append("DORMANT_ACCOUNT_SPIKE")
        risk += 0.3

    risk = min(risk, 1.0)

    if risk >= 0.7 or "BLOCKED_COUNTRY" in rules or "GEO_IMPOSSIBILITY" in rules:
        action = "BLOCK"
    elif risk >= 0.4:
        action = "REVIEW"
    else:
        action = "ALLOW"

    return AlertResult(rules_triggered=rules, risk_score=round(risk, 3), action=action)