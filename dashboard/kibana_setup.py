import requests
import json
import os
import time
from dotenv import load_dotenv

load_dotenv()

KIBANA = os.getenv("KIBANA_HOST", "http://localhost:5601")
HEADERS = {"kbn-xsrf": "true", "Content-Type": "application/json"}

def wait_for_kibana():
    print("[KIBANA] Attente de Kibana...")
    for _ in range(30):
        try:
            r = requests.get(f"{KIBANA}/api/status", timeout=5)
            if r.status_code == 200:
                print("[KIBANA] Prêt !")
                return True
        except:
            pass
        time.sleep(5)
    return False

def create_data_views():
    views = [
        {"title": "transactions*", "timeFieldName": "timestamp", "name": "Transactions"},
        {"title": "fraud_alerts*", "timeFieldName": "alert_timestamp", "name": "Fraud Alerts"},
    ]
    for view in views:
        payload = {"data_view": {"title": view["title"], "timeFieldName": view["timeFieldName"]}}
        r = requests.post(f"{KIBANA}/api/data_views/data_view", headers=HEADERS, json=payload)
        if r.status_code in [200, 409]:
            print(f"[OK] Data view: {view['name']}")
        else:
            print(f"[WARN] Data view {view['name']}: {r.status_code} {r.text[:100]}")

def create_dashboards():
    """Créer visualisations et dashboard via Saved Objects API"""
    
    # Index pattern IDs (seront créés dynamiquement)
    saved_objects = [
        # Lens visualization: Fraudes par pays
        {
            "id": "fraud-by-country",
            "type": "lens",
            "attributes": {
                "title": "Fraudes par Pays",
                "state": {
                    "datasourceStates": {},
                    "visualization": {}
                }
            }
        }
    ]
    
    print("[KIBANA] Dashboards à créer manuellement via UI (voir README)")
    print(f"[KIBANA] Accès: {KIBANA}")
    print("[KIBANA] Stack Management > Data Views > Créer 'transactions*' et 'fraud_alerts*'")
    print("[KIBANA] Dashboard > Create > Ajouter visualisations:")
    print("  1. TSVB: Fraudes/minute en temps réel (index: fraud_alerts)")
    print("  2. Pie Chart: Distribution des règles déclenchées (field: rules_triggered)")  
    print("  3. Data Table: Dernières alertes BLOCK (filter: action:BLOCK)")
    print("  4. Metric: Total transactions bloquées")
    print("  5. Bar Chart: Montants suspects par pays")
    print("  6. Line Chart: Risk score moyen dans le temps")

if __name__ == "__main__":
    if wait_for_kibana():
        create_data_views()
        create_dashboards()