import smtplib
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional
from app.core.config import settings


class EmailConfig:
    """Configuración centralizada para email"""

    @staticmethod
    def get_smtp_config() -> dict:
        """Obtener configuración SMTP"""
        return {
            "hostname": settings.smtp_host,
            "port": settings.smtp_port,
            "username": settings.smtp_username or None,
            "password": settings.smtp_password or None,
            "use_tls": False,  # MailHog no requiere TLS
            "start_tls": False,  # MailHog no requiere STARTTLS
        }


def create_email_message(
    to_email: str,
    subject: str,
    body: str,
    from_email: Optional[str] = None,
    body_type: str = "plain",
) -> MIMEMultipart:
    """
    Crear mensaje de email con formato apropiado
    """
    message = MIMEMultipart()
    message["From"] = from_email or settings.mail_from
    message["To"] = to_email
    message["Subject"] = subject

    # Agregar cuerpo del mensaje
    message.attach(MIMEText(body, body_type))

    return message


def create_invitation_email(
    to_email: str, task_title: str, list_name: str
) -> MIMEMultipart:
    """
    Crear email de invitación para asignación de tarea
    """
    subject = f"Nueva tarea asignada: {task_title}"

    body = f"""
    Hola,
    
    Te han asignado una nueva tarea en la lista "{list_name}":
    
    Tarea: {task_title}
    Lista: {list_name}
    
    Por favor, revisa tu panel de tareas para más detalles.
    
    Saludos,
    Todo App Team
    """

    return create_email_message(to_email, subject, body.strip())


def create_task_completion_email(
    to_email: str, task_title: str, list_name: str
) -> MIMEMultipart:
    """
    Crear email de notificación de tarea completada
    """
    subject = f"Tarea completada: {task_title}"

    body = f"""
    Hola,
    
    La tarea "{task_title}" de la lista "{list_name}" ha sido marcada como completada.
    
    ¡Excelente trabajo!
    
    Saludos,
    Todo App Team
    """

    return create_email_message(to_email, subject, body.strip())


def create_list_summary_email(
    to_email: str, list_name: str, completion_percentage: float
) -> MIMEMultipart:
    """
    Crear email de resumen de lista con porcentaje de completitud
    """
    subject = f"Resumen de lista: {list_name} ({completion_percentage}% completada)"

    body = f"""
    Hola,
    
    Resumen de tu lista de tareas "{list_name}":
    
    Porcentaje de completitud: {completion_percentage}%
    
    {"¡Felicidades, has completado todas las tareas!" if completion_percentage == 100 else "¡Sigue así, ya casi terminas!"}
    
    Revisa tu panel para ver los detalles completos.
    
    Saludos,
    Todo App Team
    """

    return create_email_message(to_email, subject, body.strip())


async def send_email_async(message: MIMEMultipart) -> bool:
    """
    Enviar email de forma asíncrona usando aiosmtplib
    """
    try:
        smtp_config = EmailConfig.get_smtp_config()

        async with aiosmtplib.SMTP(**smtp_config) as server:
            await server.send_message(message)

        return True

    except Exception as e:
        print(f"Error enviando email: {e}")
        return False


def send_email_sync(message: MIMEMultipart) -> bool:
    """
    Enviar email de forma síncrona (fallback)
    """
    try:
        smtp_config = EmailConfig.get_smtp_config()

        with smtplib.SMTP(smtp_config["hostname"], smtp_config["port"]) as server:
            server.send_message(message)

        return True

    except Exception as e:
        print(f"Error enviando email: {e}")
        return False
