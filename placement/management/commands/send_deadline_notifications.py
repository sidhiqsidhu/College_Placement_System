from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.utils import timezone

from placement.models import Company, JobApplication, Notification, Student


class Command(BaseCommand):
    help = "Sends deadline reminder notifications to eligible students"

    def add_arguments(self, parser):
        parser.add_argument(
            "--hours",
            type=int,
            default=24,
            help="Reminder window in hours from now (default: 24)",
        )

    def handle(self, *args, **kwargs):
        hours = kwargs["hours"]
        now = timezone.now()
        window_end = now + timedelta(hours=hours)

        companies = Company.objects.filter(
            is_active=True,
            is_ongoing=True,
            registration_deadline__gte=now,
            registration_deadline__lte=window_end,
        ).order_by("registration_deadline")

        if not companies.exists():
            self.stdout.write(self.style.WARNING("No upcoming deadlines found."))
            return

        students = list(Student.objects.select_related("user"))
        total_sent = 0

        for company in companies:
            applied_student_ids = set(
                JobApplication.objects.filter(company=company).values_list(
                    "student_id", flat=True
                )
            )

            deadline_str = timezone.localtime(company.registration_deadline).strftime(
                "%d %b %Y, %I:%M %p"
            )

            for student in students:
                if student.id in applied_student_ids:
                    continue
                if not company.is_student_eligible(student):
                    continue

                user = student.user
                title = f"Deadline reminder: {company.name}"
                message = (
                    f"Registration for {company.name} ({company.job_role}) closes on "
                    f"{deadline_str}."
                )

                already_sent = Notification.objects.filter(
                    user=user,
                    title=title,
                    message=message,
                    created_at__date=now.date(),
                ).exists()
                if already_sent:
                    continue

                Notification.objects.create(user=user, title=title, message=message)
                if user.email:
                    send_mail(
                        subject=title,
                        message=message,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[user.email],
                        fail_silently=True,
                    )
                total_sent += 1

        self.stdout.write(
            self.style.SUCCESS(f"Sent {total_sent} deadline reminders."))
