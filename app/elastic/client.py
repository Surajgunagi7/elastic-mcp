from elasticsearch import Elasticsearch
from app.config.settings import settings


def get_client():
    client = Elasticsearch(
        hosts=[settings.ELASTIC_HOST],
        basic_auth=(settings.ELASTIC_USER, settings.ELASTIC_PASSWORD),
        ca_certs="certs/http_ca.crt"
    )
    return client