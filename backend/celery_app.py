import os
import smtplib
from email.message import EmailMessage

from celery import Celery
from dotenv import load_dotenv

load_dotenv()

celery_app = Celery("expense_tracker", broker=os.getenv("REDIS_URL"))
celery_app.conf.task_ignore_result = True
celery_app.conf.broker_connection_timeout = 1
celery_app.conf.broker_transport_options = {"socket_connect_timeout": 1}


@celery_app.task(bind=True, max_retries=3, default_retry_delay=10)
def send_budget_email(self, to_email, category, month, limit, spent):
    message = EmailMessage()
    message["From"] = os.getenv("MAIL_FROM")
    message["To"] = to_email
    message["Subject"] = f"Budget exceeded: {category} ({month})"
    message.set_content(
        f"Category: {category}\n"
        f"Month: {month}\n"
        f"Limit: {limit}\n"
        f"Amount spent: {spent}\n"
    )
    try:
        with smtplib.SMTP(os.getenv("SMTP_HOST"), int(os.getenv("SMTP_PORT")), timeout=10) as smtp:
            smtp.send_message(message)
    except OSError as error:  # mail server down, etc.
        raise self.retry(exc=error)