# syntax=docker/dockerfile:1
FROM python:3.12-slim

WORKDIR /app

# Cài dependencies trước, không copy code vào — tận dụng layer cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/
COPY index.html .

# Không copy .env — sẽ được truyền qua docker-compose
EXPOSE 8000

CMD ["python", "backend/main.py"]