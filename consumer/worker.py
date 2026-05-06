import os
import sys
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from consumer.processor import process_task

load_dotenv(BASE_DIR / ".env")

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
RABBITMQ_QUEUE = os.getenv("RABBITMQ_QUEUE", "task_queue")


def callback(ch, method, properties, body):
    """Обробляє завдання з RabbitMQ."""
    task = body.decode("utf-8")
    print(f"[x] Отримано завдання: {task}")

    try:
        process_task(task)
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as exc:
        print(f"[!] Не вдалося обробити завдання: {exc}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)


def start_worker() -> None:
    """Запускає RabbitMQ consumer worker."""
    try:
        import pika
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "Пакет 'pika' не встановлено. Запустіть 'pip install -r requirements.txt'."
        ) from exc

    connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
    channel = connection.channel()

    channel.queue_declare(queue=RABBITMQ_QUEUE, durable=True)
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=RABBITMQ_QUEUE, on_message_callback=callback)

    print("[*] Очікування повідомлень. Для виходу натисніть CTRL+C.")
    channel.start_consuming()


if __name__ == "__main__":
    start_worker()
