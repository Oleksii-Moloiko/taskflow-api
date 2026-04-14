import smtplib
from email.message import EmailMessage

from app.core.config import settings


def send_email(recipient: str, subject: str, body: str) -> None:
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = settings.SMTP_FROM_EMAIL
    message["To"] = recipient
    message.set_content(body)

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as smtp:
        if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
            smtp.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
        smtp.send_message(message)


def build_welcome_email(username: str) -> tuple[str, str]:
    return (
        "Welcome to TaskFlow",
        f"Hi {username}, welcome to TaskFlow. Your workspace is ready.",
    )


def build_task_assignment_email(task_title: str, project_name: str) -> tuple[str, str]:
    return (
        "New task assignment",
        f"You have been assigned to '{task_title}' in project '{project_name}'.",
    )
