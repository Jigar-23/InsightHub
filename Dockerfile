FROM python:3.11-slim

WORKDIR /app
ENV PYTHONPATH=/app/shared

COPY pyproject.toml .
RUN pip install --no-cache-dir .

COPY shared ./shared
COPY services ./services
COPY opensearch ./opensearch

CMD ["python", "-m", "uvicorn", "services.search.app:app", "--host", "0.0.0.0", "--port", "8101"]
