# Imagen de la calculadora de cuentas del restaurante
FROM python:3.13-slim

LABEL org.opencontainers.image.source="https://github.com/PacoLabEdu/cuenta-restaurante" \
      org.opencontainers.image.description="Calculadora de cuentas de restaurante (Flask)"

# Evita archivos .pyc y muestra los logs al instante
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Primero las dependencias: esta capa se reutiliza mientras no cambie requirements.txt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Luego el código de la aplicación
COPY cuenta/ cuenta/

# Usuario sin privilegios de administrador
RUN useradd --create-home appuser
USER appuser

EXPOSE 5000

# Comprueba cada 30 s que la aplicación responda en /salud
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/salud')"

# Servidor WSGI de producción con 2 procesos
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "cuenta.app:app"]
