import logging

from app.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

RABBITMQ_URL = settings.rabbitmq_url
RABBITMQ_QUEUE = settings.rabbitmq_queue


def get_rabbitmq_queue_name() -> str:
    return RABBITMQ_QUEUE


def get_connection_parameters():
    try:
        import pika
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "Пакет 'pika' не встановлено. Запустіть 'pip install -r requirements.txt'."
        ) from exc

    parameters = pika.URLParameters(RABBITMQ_URL)
    parameters.socket_timeout = settings.broker_connection_timeout
    parameters.blocked_connection_timeout = settings.broker_connection_timeout
    parameters.stack_timeout = settings.broker_connection_timeout
    parameters.connection_attempts = 1
    parameters.retry_delay = 0
    return parameters


def check_rabbitmq_connection() -> bool:
    try:
        import pika
    except ModuleNotFoundError:
        return False

    try:
        connection = pika.BlockingConnection(get_connection_parameters())
        connection.close()
        return True
    except Exception:
        return False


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
            properties=pika.BasicProperties(delivery_mode=2),
        )
        logger.info("rabbitmq_task_published queue=%s task=%s", RABBITMQ_QUEUE, message)
    finally:
        connection.close()
