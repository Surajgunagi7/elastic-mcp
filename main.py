import argparse
from app.utils.logger import get_logger

logger = get_logger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Elastic MCP Server")
    parser.add_argument("--port", type=int, help="Run server in HTTP mode on this port")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Host for HTTP mode")

    args, _ = parser.parse_known_args()

    logger.info("Starting Elastic MCP Server")

    if args.port:
        from app.server import create_server
        mcp = create_server(host=args.host, port=args.port)
        logger.info("Running in HTTP mode on %s:%d", args.host, args.port)
        mcp.run(transport="streamable-http")
    else:
        from app.server import create_server
        mcp = create_server()
        logger.info("Running in stdio mode")
        mcp.run()


if __name__ == "__main__":
    main()