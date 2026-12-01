FROM alpine:3.20

# Install Docker CLI and Docker Compose plugin
RUN apk add --no-cache \
    docker-cli \
    docker-cli-compose \
    python3 \
    py3-pip \
    curl \
    bash

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --break-system-packages -r requirements.txt

COPY server.py .

EXPOSE 8080

CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:8080", "--timeout", "300", "server:app"]
