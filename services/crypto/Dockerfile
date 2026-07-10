FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py docker-entrypoint.sh ./
COPY src ./src

# Mínimo privilegio: usuario sin shell ni root; storage escribible solo por él
RUN useradd --system --uid 10001 --no-create-home appuser \
  && mkdir -p storage/certificates storage/documents storage/ca \
  && chown -R appuser:appuser storage \
  && chmod +x docker-entrypoint.sh

USER appuser

EXPOSE 8000

ENTRYPOINT ["./docker-entrypoint.sh"]
