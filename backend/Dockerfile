FROM python:3.12-slim

WORKDIR /app

# Evitar archivos .pyc y habilitar salida sin buffer para logs en Docker
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

# Al iniciar: aplica migraciones pendientes con Alembic y levanta Uvicorn
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
