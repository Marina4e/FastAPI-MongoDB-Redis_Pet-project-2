import logging

from consumer.processor import process_task
from producer.producer import get_connection_parameters, get_rabbitmq_queue_name

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def callback(ch, method, properties, body):
    """Обробляє завдання з RabbitMQ."""
    task = body.decode("utf-8")
    logger.info("rabbitmq_task_received task=%s", task)

    try:
        process_task(task)
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as exc:
        logger.exception("rabbitmq_task_failed task=%s error=%s", task, exc)
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)


def start_worker() -> None:
    """Запускає RabbitMQ consumer worker."""
    try:
        import pika
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "Пакет 'pika' не встановлено. Запустіть 'pip install -r requirements.txt'."
        ) from exc

    connection = pika.BlockingConnection(get_connection_parameters())
    channel = connection.channel()
    queue_name = get_rabbitmq_queue_name()

    channel.queue_declare(queue=queue_name, durable=True)
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=queue_name, on_message_callback=callback)

    logger.info("rabbitmq_consumer_started queue=%s", queue_name)
    channel.start_consuming()


if __name__ == "__main__":
    start_worker()
