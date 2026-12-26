from app.workers.celery_app import celery_app

with celery_app.connection_for_write() as conn:
    conn.ensure_connection(max_retries=1)
print("Broker: OK")

celery_app.backend.client.ping()
print("Result backend: OK")
