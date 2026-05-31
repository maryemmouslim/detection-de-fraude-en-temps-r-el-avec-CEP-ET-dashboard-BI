import json
import time
import uuid
import os
import pandas as pd
import random
from datetime import datetime
from kafka import KafkaProducer
from dotenv import load_dotenv

load_dotenv()

DATASET_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "creditcard.csv")

COUNTRIES = ["FR", "US", "MA", "DE", "GB", "ES", "BR", "RU", "CN", "NG"]
BLOCKED_COUNTRIES = ["RU", "CN", "NG"]
MERCHANTS = ["Amazon", "Netflix", "Uber", "Airbnb", "Booking", "AliExpress", "PayPal", "Steam"]
USERS = [f"user_{i}" for i in range(1, 201)]

producer = KafkaProducer(
    bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"),
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    key_serializer=lambda k: k.encode("utf-8"),
)

def load_dataset():
    print(f"[PRODUCER] Chargement du dataset : {DATASET_PATH}")
    df = pd.read_csv(DATASET_PATH)
    print(f"[PRODUCER] {len(df)} transactions chargées ({df['Class'].sum()} fraudes)")
    return df

def row_to_transaction(row):
    is_fraud = int(row["Class"]) == 1
    user_id = random.choice(USERS[:10]) if is_fraud else random.choice(USERS)
    country = random.choice(BLOCKED_COUNTRIES) if is_fraud else random.choice(COUNTRIES[:7])
    amount = float(row["Amount"])
    if amount == 0:
        amount = round(random.uniform(1, 10), 2)

    return {
        "transaction_id": str(uuid.uuid4()),
        "user_id": user_id,
        "amount": round(amount, 2),
        "currency": "EUR",
        "merchant": random.choice(MERCHANTS),
        "country": country,
        "ip_address": f"{random.randint(1,255)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(0,255)}",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "success": random.random() > 0.6 if is_fraud else random.random() > 0.05,
        "device_id": str(uuid.uuid4()),
        "card_last4": str(random.randint(1000, 9999)),
        "is_fraud_label": is_fraud,  # label réel pour validation
        "original_amount": float(row["Amount"]),
        "v1": float(row["V1"]),
        "v2": float(row["V2"]),
        "v3": float(row["V3"]),
    }

def run():
    topic = os.getenv("KAFKA_TOPIC_TRANSACTIONS", "transactions")
    df = load_dataset()
    print(f"[PRODUCER] Envoi vers topic '{topic}'...")
    count = 0
    fraud_count = 0

    # Boucle infinie sur le dataset (repart du début quand terminé)
    while True:
        df_shuffled = df.sample(frac=1).reset_index(drop=True)  # mélanger à chaque cycle
        for _, row in df_shuffled.iterrows():
            tx = row_to_transaction(row)
            producer.send(topic, key=tx["user_id"], value=tx)
            count += 1
            if tx["is_fraud_label"]:
                fraud_count += 1
            if count % 200 == 0:
                print(f"[PRODUCER] {count} transactions envoyées | {fraud_count} fraudes réelles")
            time.sleep(random.uniform(0.02, 0.08))

if __name__ == "__main__":
    run()