from django.contrib.auth import get_user_model

from celery import shared_task
from django.core.mail import send_mail
from django_celery_project import settings
from django.utils import timezone
from datetime import timedelta


@shared_task(bind=True)
def send_mail_func(self, item, emails):
    users = get_user_model().objects.all()
    print(users)
    #timezone.localtime(users.date_time) + timedelta(days=2)
    mail_subject = "千江月社區電表異常警告"
    message = "已失聯一小時之電表為: " + item
    #to_email = emails
    print(emails)
    send_mail(
        subject = mail_subject,
        message=message,
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=emails,
        fail_silently=False,
    )
    return "Done"
