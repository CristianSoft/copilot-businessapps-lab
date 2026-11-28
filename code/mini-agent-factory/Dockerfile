# Mini Agent Factory · MCP server image (Engineer Verduga)
FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY factory ./factory
RUN pip install --no-cache-dir ".[foundry,mcp]"
ENV FACTORY_PROVIDER=foundry \
    FACTORY_ROOT=/data \
    PORT=8765
EXPOSE 8765
CMD ["python", "-m", "factory.mcp_server"]
