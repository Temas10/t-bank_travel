from celery import shared_task
import httpx
from app.database import SessionLocal
from app.models import PlanItem
import asyncio

@shared_task(bind=True, max_retries=3)
def book_external(self, item_id: int, external_api: str):
    """Асинхронное бронирование во внешней системе"""
    db = SessionLocal()
    try:
        item = db.query(PlanItem).get(item_id)
        if not item:
            return

        # Пример вызова внешнего API
        with httpx.Client() as client:
            response = client.post(external_api, json=item.data)
            response.raise_for_status()
            # Обновляем статус элемента
            item.status = "confirmed"
            db.commit()
    except Exception as e:
        # Повторная попытка
        self.retry(exc=e, countdown=60 * (self.request.retries + 1))
    finally:
        db.close()