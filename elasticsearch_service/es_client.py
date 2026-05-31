import os
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

load_dotenv()

def get_es_client() -> Elasticsearch:
    return Elasticsearch(os.getenv("ES_HOST", "http://localhost:9200"))