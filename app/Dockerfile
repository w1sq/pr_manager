FROM python:3.12-slim as builder

COPY app app

RUN pip install --no-cache-dir -e app/

FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app:/app/src:$PYTHONPATH

COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY --from=builder /app /app

RUN chmod +x /app/start.sh

CMD ["/app/start.sh"]
