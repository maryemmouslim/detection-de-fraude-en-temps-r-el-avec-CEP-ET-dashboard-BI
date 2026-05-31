import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from elasticsearch_service.es_client import get_es_client
from elasticsearch_service.index_mappings import TRANSACTION_MAPPING, ALERT_MAPPING
from dotenv import load_dotenv

load_dotenv()

def init_indices():
    es = get_es_client()
    indices = {
        "transactions": TRANSACTION_MAPPING,
        "fraud_alerts": ALERT_MAPPING,
    }
    for index_name, mapping in indices.items():
        if not es.indices.exists(index=index_name):
            es.indices.create(index=index_name, body=mapping)
            print(f"[OK] Index créé : {index_name}")
        else:
            print(f"[INFO] Index existe déjà : {index_name}")

if __name__ == "__main__":
    init_indices()