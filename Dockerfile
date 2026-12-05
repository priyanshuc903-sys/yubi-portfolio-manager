FROM python:3.12.8-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY pyproject.toml .
COPY src ./src
COPY data ./data
RUN pip install --no-cache-dir --no-deps .
CMD ["aegispm", "--days", "504", "--accounts", "50"]
