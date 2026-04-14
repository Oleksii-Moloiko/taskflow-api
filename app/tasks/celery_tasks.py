from app.services.email_service import build_task_assignment_email, build_welcome_email, send_email
from app.tasks.celery_app import celery_app


@celery_app.task
def send_welcome_email_task(recipient: str, username: str) -> None:
    subject, body = build_welcome_email(username)
    send_email(recipient, subject, body)


@celery_app.task
def send_task_assignment_email_task(recipient: str, task_title: str, project_name: str) -> None:
    subject, body = build_task_assignment_email(task_title, project_name)
    send_email(recipient, subject, body)
