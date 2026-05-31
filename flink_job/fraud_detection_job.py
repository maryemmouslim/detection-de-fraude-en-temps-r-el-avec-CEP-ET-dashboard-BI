import json
import os
import time
from kafka import KafkaConsumer, KafkaProducer
from dotenv import load_dotenv
from flink_job.enrichment import process_transaction

load_dotenv()

def run_job():
    consumer = KafkaConsumer(
        os.getenv("KAFKA_TOPIC_TRANSACTIONS", "transactions"),
        bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"),
        value_deserializer=lambda m: json.loads(m.decode("utf-8")),
        group_id="fraud-detection-group",
        auto_offset_reset="latest",
        enable_auto_commit=True,
    )

    producer = KafkaProducer(
        bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"),
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    )

    alert_topic = os.getenv("KAFKA_TOPIC_ALERTS", "fraud_alerts")
    count = 0
    blocked = 0

    print("[CEP ENGINE] Démarrage de la détection de fraude...")

    for msg in consumer:
        tx = msg.value
        start = time.time()

        try:
            alert = process_transaction(tx)
            elapsed_ms = (time.time() - start) * 1000

            if alert:
                producer.send(alert_topic, value=alert)
                if alert["action"] == "BLOCK":
                    blocked += 1
                    print(f"[BLOCK] {tx['user_id']} | {tx['amount']}€ | {tx['country']} | "
                          f"rules={alert['rules_triggered']} | risk={alert['risk_score']} | {elapsed_ms:.1f}ms")
                elif alert["action"] == "REVIEW":
                    print(f"[REVIEW] {tx['user_id']} | {tx['amount']}€ | risk={alert['risk_score']} | {elapsed_ms:.1f}ms")
        except Exception as e:
            print(f"[ERROR] {e}")

        count += 1
        if count % 500 == 0:
            print(f"[STATS] {count} transactions traitées | {blocked} bloquées")

if __name__ == "__main__":
    run_job()