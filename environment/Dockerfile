FROM python:3.12-slim

WORKDIR /app
RUN pip install --no-cache-plugin --no-cache-dir pytest==8.3.4

COPY app/cert_sync.py /app/cert_sync.py
