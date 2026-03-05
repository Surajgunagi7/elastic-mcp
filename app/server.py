from mcp.server.fastmcp import FastMCP

from app.tools.elastic_tools import register_elastic_tools
from app.utils.logger import get_logger

logger = get_logger(__name__)


def create_server(host: str = "127.0.0.1", port: int = 8000) -> FastMCP:
    logger.info("Creating MCP server (host=%s, port=%d)", host, port)

    mcp = FastMCP("Elastic MCP Server", host=host, port=port)

    register_elastic_tools(mcp)

    return mcp