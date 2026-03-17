from celery import Celery
from src.config import broker_url, result_backend
from src.mail import mail, create_message
from asgiref.sync import sync_to_async
import asyncio

c_app = Celery()

c_app.config_from_object('src.config')



@c_app.task()
def send_email_task(recipients: list[str], subject: str, html_message: str):
    message = create_message(
        recipients=recipients, 
        subject=subject, 
        body=html_message
    )

    asyncio.run(mail.send_message(message))
    
    # sync_to_async(mail.send_message)(message) # send email asynchronously using asgiref
    