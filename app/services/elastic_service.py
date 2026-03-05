from app.elastic.client import get_client
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ElasticService:

    def __init__(self):
        self.client = get_client()

    # ------------------------------------------------------------------
    # Cluster
    # ------------------------------------------------------------------

    def cluster_health(self) -> dict:
        """Return cluster health info."""
        logger.info("Fetching cluster health")
        result = self.client.cluster.health()
        logger.debug("Cluster status: %s", result.get("status"))
        return result.body

    def get_shards(self, index: str | None = None) -> list[dict]:
        """Return shard allocation info, optionally filtered to one index."""
        logger.info("Fetching shards (index=%s)", index or "*")
        columns = ["index", "shard", "prirep", "state", "node", "docs", "store"]
        response = self.client.cat.shards(index=index, h=columns, format="json")
        return response.body

    # ------------------------------------------------------------------
    # Indices
    # ------------------------------------------------------------------

    def list_indices(self) -> list[dict]:
        """Return a summary list of all indices."""
        logger.info("Listing indices")
        response = self.client.cat.indices(format="json", h="index,health,status,pri,rep,docs.count,store.size")
        return response.body

    def get_mappings(self, index: str) -> dict:
        """Return the field mappings for the given index."""
        logger.info("Fetching mappings for index: %s", index)
        response = self.client.indices.get_mapping(index=index)
        return response.body

    # ------------------------------------------------------------------
    # Documents
    # ------------------------------------------------------------------

    def search(self, index: str, query: dict, size: int = 10) -> dict:
        """Execute a DSL search query against the given index."""
        logger.info("Searching index '%s' (size=%d)", index, size)
        response = self.client.search(index=index, body=query, size=size)
        result = response.body
        logger.debug("Search returned %d hits", result["hits"]["total"]["value"])
        return result

    def count_documents(self, index: str, query: dict | None = None) -> dict:
        """Return the document count for the given index, with an optional filter query."""
        logger.info("Counting documents in index '%s'", index)
        body = {"query": query} if query else {}
        response = self.client.count(index=index, body=body)
        return response.body

    # ------------------------------------------------------------------
    # ES|QL
    # ------------------------------------------------------------------

    def esql_query(self, query: str) -> dict:
        """Run an ES|QL query and return tabular results."""
        logger.info("Running ES|QL query")
        response = self.client.esql.query(body={"query": query})
        return response.body