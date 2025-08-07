# Multi-stage build para optimizar tamaño de imagen
FROM python:3.11-slim as builder

# Variables de entorno para Python
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Crear directorio de trabajo
WORKDIR /app

# Copiar requirements y instalar dependencias
COPY requirements.txt .
RUN pip install --user -r requirements.txt

# Segunda etapa - imagen final
FROM python:3.11-slim

# Variables de entorno
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Instalar solo dependencias runtime necesarias
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Crear usuario no-root PRIMERO
RUN adduser --disabled-password --gecos '' appuser

# Crear directorio de trabajo y dar permisos
WORKDIR /app
RUN chown appuser:appuser /app

# Cambiar a appuser ANTES de copiar dependencias
USER appuser

# Copiar dependencias instaladas a ubicación accesible para appuser
COPY --from=builder --chown=appuser:appuser /root/.local /home/appuser/.local

# Actualizar PATH para appuser
ENV PATH=/home/appuser/.local/bin:$PATH

# Copiar TODO el proyecto (incluye app/ y tests/ automáticamente)
COPY --chown=appuser:appuser . .

# Exponer puerto
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# Comando por defecto
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]