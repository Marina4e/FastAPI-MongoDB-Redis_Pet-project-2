import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
RABBITMQ_QUEUE = os.getenv("RABBITMQ_QUEUE", "task_queue")


def get_rabbitmq_queue_name() -> str:
    return RABBITMQ_QUEUE


def get_connection_parameters():
    try:
        import pika
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "Пакет 'pika' не встановлено. Запустіть 'pip install -r requirements.txt'."
        ) from exc

    return pika.URLParameters(RABBITMQ_URL)


def publish_message(message: str) -> None:
    """Публікує повідомлення про завдання в RabbitMQ."""
    try:
        import pika
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "Пакет 'pika' не встановлено. Запустіть 'pip install -r requirements.txt'."
        ) from exc

    connection = pika.BlockingConnection(get_connection_parameters())
    channel = connection.channel()

    try:
        channel.queue_declare(queue=RABBITMQ_QUEUE, durable=True)
        channel.basic_publish(
            exchange="",
            routing_key=RABBITMQ_QUEUE,
            body=message.encode("utf-8"),
            properties=pika.BasicProperties(
                delivery_mode=2,
            ),
        )
        print(f"[x] Надіслано завдання в RabbitMQ: {message}")
    finally:
        connection.close()
