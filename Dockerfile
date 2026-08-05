FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml ./
RUN pip install --no-cache-dir .[notion,google]

COPY src/ ./src/

EXPOSE 8000

CMD ["uvicorn", "mcpx.server:app", "--host", "0.0.0.0", "--port", "8000"]
