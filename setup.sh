#!/bin/bash
set -e

echo "========================================"
echo "  FRAUD DETECTION PLATFORM - SETUP"
echo "========================================"

# 1. Démarrer les services Docker
echo "[1/7] Démarrage des services Docker..."
docker-compose up -d
sleep 15

# 2. Installer les dépendances Python
echo "[2/7] Installation des dépendances Python..."
pip install -r requirements.txt --quiet

# 3. Init Kafka topics
echo "[3/7] Création des topics Kafka..."
python scripts/init_kafka_topics.py

# 4. Init Elasticsearch
echo "[4/7] Création des index Elasticsearch..."
sleep 10
python scripts/init_elasticsearch.py

# 5. Entraîner le modèle ML
echo "[5/7] Entraînement du modèle Isolation Forest..."
python scripts/train_model.py

# 6. Setup Kibana
echo "[6/7] Configuration Kibana..."
python dashboard/kibana_setup.py

echo "[7/7] Setup terminé !"
echo ""
echo "========================================"
echo "  COMMANDES DE DÉMARRAGE"
echo "========================================"
echo ""
echo "Terminal 1 - Moteur CEP (consommateur Kafka):"
echo "  python -m flink_job.fraud_detection_job"
echo ""
echo "Terminal 2 - Producteur de transactions:"
echo "  python -m producer.transaction_producer"
echo ""
echo "Kibana Dashboard: http://localhost:5601"
echo "Elasticsearch:    http://localhost:9200"
echo "========================================"