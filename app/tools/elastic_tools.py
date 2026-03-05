"""
elastic_tools.py
All MCP tools for the Elasticsearch MCP server are registered here.
Tools are thin wrappers — all Elasticsearch logic lives in ElasticService.
"""

import json
from mcp.server.fastmcp import FastMCP

from app.services.elastic_service import ElasticService
from app.utils.logger import get_logger

logger = get_logger(__name__)


def register_elastic_tools(mcp: FastMCP) -> None:
    """Register all Elasticsearch tools on the given FastMCP instance."""

    service = ElasticService()

    # ------------------------------------------------------------------
    # 1. list_indices
    # ------------------------------------------------------------------
    @mcp.tool()
    def list_indices() -> str:
        """
        List all indices in the Elasticsearch cluster.

        Use this tool when the user wants to:
        - Discover what indices or data streams exist
        - Get an overview of index health, document counts, and storage size
        - Decide which index to query before running a search

        Returns a JSON array of objects with fields:
        index, health, status, pri (primary shards), rep (replica shards),
        docs.count, store.size
        """
        try:
            result = service.list_indices()
            return json.dumps(result, indent=2)
        except Exception as e:
            logger.error("list_indices failed: %s", e)
            return json.dumps({"error": str(e)})

    # ------------------------------------------------------------------
    # 2. cluster_health
    # ------------------------------------------------------------------
    @mcp.tool()
    def cluster_health() -> str:
        """
        Get the overall health status of the Elasticsearch cluster.

        Use this tool when the user wants to:
        - Check if the cluster is healthy (green / yellow / red)
        - Investigate cluster-level issues such as unassigned shards
        - Get a quick operational summary (number of nodes, shards, tasks)

        Returns a JSON object with cluster name, status, node counts, shard
        counts, and pending tasks.
        """
        try:
            result = service.cluster_health()
            return json.dumps(result, indent=2)
        except Exception as e:
            logger.error("cluster_health failed: %s", e)
            return json.dumps({"error": str(e)})

    # ------------------------------------------------------------------
    # 3. get_mappings
    # ------------------------------------------------------------------
    @mcp.tool()
    def get_mappings(index: str) -> str:
        """
        Retrieve the field mappings for a specific index.

        Use this tool when the user wants to:
        - Understand the schema / structure of an index before searching
        - Find out which fields exist and their data types (keyword, text, date, etc.)
        - Build correct search or aggregation queries

        Args:
            index: Name of the Elasticsearch index.

        Returns a JSON object containing the full mapping definition for the index.
        """
        try:
            result = service.get_mappings(index)
            return json.dumps(result, indent=2)
        except Exception as e:
            logger.error("get_mappings failed for index '%s': %s", index, e)
            return json.dumps({"error": str(e)})

    # ------------------------------------------------------------------
    # 4. get_shards
    # ------------------------------------------------------------------
    @mcp.tool()
    def get_shards(index: str | None = None) -> str:
        """
        Get shard allocation details for the cluster or a specific index.

        Use this tool when the user wants to:
        - Diagnose unassigned or relocating shards
        - Check shard distribution across nodes
        - Investigate storage or replication concerns at the shard level

        Args:
            index: Optional index name. If omitted, returns shards for all indices.

        Returns a JSON array of shard records with fields:
        index, shard, prirep (primary/replica), state, node, docs, store.
        """
        try:
            result = service.get_shards(index)
            return json.dumps(result, indent=2)
        except Exception as e:
            logger.error("get_shards failed: %s", e)
            return json.dumps({"error": str(e)})

    # ------------------------------------------------------------------
    # 5. search
    # ------------------------------------------------------------------
    @mcp.tool()
    def search(index: str, query: dict, size: int = 10) -> str:
        """
        Execute an Elasticsearch DSL search query against an index.

        Use this tool when the user wants to:
        - Search for documents matching specific criteria
        - Run full-text, term, range, bool, or aggregation queries
        - Retrieve a set number of documents from an index

        Args:
            index: Name of the index to search.
            query:  Elasticsearch Query DSL body. Examples:
                    {"query": {"match_all": {}}}
                    {"query": {"match": {"message": "error"}}}
                    {"query": {"range": {"timestamp": {"gte": "now-1h"}}}}
            size:   Maximum number of hits to return (default: 10).

        Returns the raw Elasticsearch search response including hits, _score,
        _source, and total count.
        """
        try:
            result = service.search(index, query, size)
            return json.dumps(result, indent=2, default=str)
        except Exception as e:
            logger.error("search failed on index '%s': %s", index, e)
            return json.dumps({"error": str(e)})

    # ------------------------------------------------------------------
    # 6. esql_query
    # ------------------------------------------------------------------
    @mcp.tool()
    def esql_query(query: str) -> str:
        """
        Run an ES|QL (Elasticsearch Query Language) query.

        Use this tool when the user wants to:
        - Run SQL-like analytical queries across Elasticsearch indices
        - Perform aggregations, filters, or transformations using ES|QL syntax
        - Get tabular results back from Elasticsearch

        Args:
            query: A valid ES|QL query string. Examples:
                   "FROM logs-* | WHERE level == 'error' | LIMIT 20"
                   "FROM sales | STATS avg_price = AVG(price) BY category"

        Returns a JSON object with columns (names and types) and values (rows).
        """
        try:
            result = service.esql_query(query)
            return json.dumps(result, indent=2, default=str)
        except Exception as e:
            logger.error("esql_query failed: %s", e)
            return json.dumps({"error": str(e)})

    # ------------------------------------------------------------------
    # 7. count_documents
    # ------------------------------------------------------------------
    @mcp.tool()
    def count_documents(index: str, query: dict | None = None) -> str:
        """
        Count documents in an index, with an optional filter query.

        Use this tool when the user wants to:
        - Know how many documents exist in an index
        - Count documents matching a specific filter without fetching them
        - Quickly validate data volume before running a full search

        Args:
            index: Name of the Elasticsearch index.
            query: Optional Elasticsearch query clause to filter the count.
                   Example: {"match": {"status": "active"}}
                   If omitted, counts all documents.

        Returns a JSON object with a "count" field and shard information.
        """
        try:
            result = service.count_documents(index, query)
            return json.dumps(result, indent=2)
        except Exception as e:
            logger.error("count_documents failed on index '%s': %s", index, e)
            return json.dumps({"error": str(e)})

    logger.info("Registered %d elastic tools", 7)
