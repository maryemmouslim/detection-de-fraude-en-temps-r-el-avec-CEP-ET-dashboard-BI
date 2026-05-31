import os
import time
from kafka.admin import KafkaAdminClient, NewTopic
from kafka.errors import TopicAlreadyExistsError
from dotenv import load_dotenv

load_dotenv()

def create_topics():
    admin = KafkaAdminClient(
        bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP_SERVERS"),
        client_id="fraud-admin"
    )
    topics = [
        NewTopic(name=os.getenv("KAFKA_TOPIC_TRANSACTIONS"), num_partitions=3, replication_factor=1),
        NewTopic(name=os.getenv("KAFKA_TOPIC_ALERTS"), num_partitions=3, replication_factor=1),
    ]
    for topic in topics:
        try:
            admin.create_topics([topic])
            print(f"[OK] Topic créé : {topic.name}")
        except TopicAlreadyExistsError:
            print(f"[INFO] Topic existe déjà : {topic.name}")
    admin.close()

if __name__ == "__main__":
    time.sleep(5)
    create_topics()