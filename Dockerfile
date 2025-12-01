# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Installation des dépendances système pour Pillow (anti-bot)
RUN apt-get update && apt-get install -y \
    libjpeg-dev \
    zlib1g-dev \
    libpng-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Créer l'utilisateur non-root
RUN useradd -m -u 1000 gauth && chown -R gauth:gauth /app
USER gauth

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]