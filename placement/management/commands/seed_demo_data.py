from datetime import timedelta, date
from decimal import Decimal
import random

from django.core.management.base import BaseCommand
from django.utils import timezone

from placement.models import (
    User,
    Student,
    Company,
    JobApplication,
    OffCampusPlacement,
    Notification,
)


class Command(BaseCommand):
    help = 'Seeds demo data for placement system'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Delete previously generated demo records and recreate them',
        )

    def handle(self, *args, **options):
        random.seed(42)

        if options['reset']:
            self._reset_demo_data()

        self._create_staff_users()
        companies = self._create_companies()
        students = self._create_students()
        self._create_applications(students, companies)
        self._sync_student_placement_status(students)
        self._create_offcampus(students)
        self._create_notifications(students)

        self.stdout.write(self.style.SUCCESS('Demo data seeding complete.'))
        self.stdout.write(self.style.SUCCESS('Demo login credentials:'))
        self.stdout.write('  Placement Admin -> username: placement_admin / password: admin123')
        self.stdout.write('  Management      -> username: management / password: admin123')
        self.stdout.write('  Students         -> username: demo_student_001 ... demo_student_024 / password: student123')

    def _reset_demo_data(self):
        demo_usernames = [f'demo_student_{index:03d}' for index in range(1, 25)]

        OffCampusPlacement.objects.filter(student__user__username__in=demo_usernames).delete()
        JobApplication.objects.filter(student__user__username__in=demo_usernames).delete()
        Notification.objects.filter(user__username__in=demo_usernames).delete()
        Student.objects.filter(user__username__in=demo_usernames).delete()
        User.objects.filter(username__in=demo_usernames).delete()

        Company.objects.filter(name__startswith='Demo ').delete()

        self.stdout.write(self.style.WARNING('Existing demo records removed.'))

    def _create_staff_users(self):
        if not User.objects.filter(username='placement_admin').exists():
            User.objects.create_user(
                username='placement_admin',
                email='placement@college.edu',
                password='admin123',
                first_name='Placement',
                last_name='Officer',
                user_type='placement_admin',
                is_staff=True,
            )

        if not User.objects.filter(username='management').exists():
            User.objects.create_user(
                username='management',
                email='management@college.edu',
                password='admin123',
                first_name='College',
                last_name='Management',
                user_type='college_management',
                is_staff=True,
            )

    def _create_companies(self):
        now = timezone.now()
        companies_data = [
            {
                'name': 'Demo Infosys',
                'category': 'mass',
                'job_role': 'Systems Engineer',
                'ctc': Decimal('4.20'),
                'job_location': 'Chennai',
                'min_tenth': 60,
                'min_twelfth': 60,
                'min_cgpa': 6.0,
                'max_backlogs': 1,
                'eligible_courses': 'BTech,MTech,BCA,MCA',
                'eligible_branches': 'CSE,ECE,EEE,MECH,CIVIL,IT',
                'registration_deadline': now + timedelta(days=14),
                'exam_date': now + timedelta(days=18),
                'interview_date': now + timedelta(days=24),
                'is_ongoing': True,
            },
            {
                'name': 'Demo TCS Digital',
                'category': 'core',
                'job_role': 'Software Developer',
                'ctc': Decimal('7.50'),
                'job_location': 'Bengaluru',
                'min_tenth': 65,
                'min_twelfth': 65,
                'min_cgpa': 7.0,
                'max_backlogs': 0,
                'eligible_courses': 'BTech,MCA',
                'eligible_branches': 'CSE,IT,ECE',
                'registration_deadline': now + timedelta(days=10),
                'exam_date': now + timedelta(days=15),
                'interview_date': now + timedelta(days=20),
                'is_ongoing': True,
            },
            {
                'name': 'Demo Zoho Corp',
                'category': 'dream',
                'job_role': 'Product Engineer',
                'ctc': Decimal('11.00'),
                'job_location': 'Chennai',
                'min_tenth': 70,
                'min_twelfth': 70,
                'min_cgpa': 8.0,
                'max_backlogs': 0,
                'eligible_courses': 'BTech,MCA',
                'eligible_branches': 'CSE,IT',
                'registration_deadline': now + timedelta(days=7),
                'exam_date': now + timedelta(days=12),
                'interview_date': now + timedelta(days=16),
                'is_ongoing': True,
            },
            {
                'name': 'Demo HCL Tech',
                'category': 'mass',
                'job_role': 'Graduate Engineer Trainee',
                'ctc': Decimal('4.00'),
                'job_location': 'Noida',
                'min_tenth': 55,
                'min_twelfth': 55,
                'min_cgpa': 6.0,
                'max_backlogs': 1,
                'eligible_courses': 'BTech,BCA,MCA',
                'eligible_branches': 'CSE,ECE,EEE,MECH,CIVIL,IT',
                'registration_deadline': now - timedelta(days=5),
                'exam_date': now - timedelta(days=2),
                'interview_date': now + timedelta(days=3),
                'is_ongoing': False,
            },
            {
                'name': 'Demo Wipro Elite',
                'category': 'core',
                'job_role': 'Project Engineer',
                'ctc': Decimal('5.50'),
                'job_location': 'Hyderabad',
                'min_tenth': 60,
                'min_twelfth': 60,
                'min_cgpa': 6.5,
                'max_backlogs': 0,
                'eligible_courses': 'BTech,MTech,MCA',
                'eligible_branches': 'CSE,ECE,IT,EEE',
                'registration_deadline': now + timedelta(days=11),
                'exam_date': now + timedelta(days=16),
                'interview_date': now + timedelta(days=22),
                'is_ongoing': True,
            },
        ]

        companies = []
        for data in companies_data:
            company, _ = Company.objects.get_or_create(
                name=data['name'],
                job_role=data['job_role'],
                defaults={
                    'category': data['category'],
                    'description': f"Campus hiring drive for {data['job_role']} role.",
                    'website': 'https://example.com',
                    'job_description': 'Strong fundamentals and communication skills preferred.',
                    'ctc': data['ctc'],
                    'job_location': data['job_location'],
                    'min_tenth': data['min_tenth'],
                    'min_twelfth': data['min_twelfth'],
                    'min_cgpa': data['min_cgpa'],
                    'max_backlogs': data['max_backlogs'],
                    'eligible_courses': data['eligible_courses'],
                    'eligible_branches': data['eligible_branches'],
                    'registration_deadline': data['registration_deadline'],
                    'exam_date': data['exam_date'],
                    'interview_date': data['interview_date'],
                    'is_active': True,
                    'is_ongoing': data['is_ongoing'],
                },
            )
            companies.append(company)

        self.stdout.write(self.style.SUCCESS(f'Companies ready: {len(companies)}'))
        return companies

    def _create_students(self):
        first_names = [
            'Aarav', 'Nivetha', 'Karthik', 'Priya', 'Harish', 'Meena', 'Arjun', 'Divya',
            'Sanjay', 'Keerthana', 'Rahul', 'Anitha', 'Vignesh', 'Sowmya', 'Manoj', 'Pavithra',
            'Rohit', 'Shalini', 'Akash', 'Lavanya', 'Pranav', 'Sneha', 'Gokul', 'Harini',
        ]
        last_names = [
            'Kumar', 'Ravi', 'Prasad', 'Sharma', 'Iyer', 'Rajan', 'Nair', 'Sundar',
            'Mohan', 'Krishnan', 'Babu', 'Rao', 'Das', 'Menon', 'Patel', 'Singh',
            'Verma', 'Sridhar', 'Muthu', 'Selvi', 'Varma', 'Narayan', 'Balan', 'Devi',
        ]

        courses = ['BTech', 'MCA', 'BCA', 'MTech']
        branches = ['CSE', 'IT', 'ECE', 'EEE', 'MECH', 'CIVIL']
        sections = ['A', 'B', 'C']
        genders = ['Male', 'Female']

        students = []
        for index in range(1, 25):
            username = f'demo_student_{index:03d}'
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@demo.edu',
                    'first_name': first_names[index - 1],
                    'last_name': last_names[index - 1],
                    'user_type': 'student',
                    'phone': f'987650{index:04d}',
                },
            )
            if created:
                user.set_password('student123')
                user.save()

            student, _ = Student.objects.get_or_create(
                user=user,
                defaults={
                    'usn': f'DEMO{index:03d}',
                    'course': courses[index % len(courses)],
                    'branch': branches[index % len(branches)],
                    'section': sections[index % len(sections)],
                    'tenth_percentage': round(58 + (index % 12) * 3.1, 2),
                    'twelfth_percentage': round(56 + (index % 11) * 3.3, 2),
                    'cgpa': round(6.0 + (index % 10) * 0.35, 2),
                    'current_backlogs': 0 if index % 4 else 1,
                    'date_of_birth': date(2002, (index % 12) + 1, (index % 27) + 1),
                    'gender': genders[index % len(genders)],
                    'address': f'Demo Address {index}, Salem, Tamil Nadu',
                    'placement_status': 'unplaced',
                    'companies_placed': 0,
                },
            )
            students.append(student)

        self.stdout.write(self.style.SUCCESS(f'Students ready: {len(students)}'))
        return students

    def _create_applications(self, students, companies):
        status_pool = ['applied', 'shortlisted', 'selected', 'rejected', 'offer_accepted']
        status_weights = [30, 20, 18, 20, 12]

        created_count = 0
        for student in students:
            eligible_companies = [company for company in companies if company.is_student_eligible(student)]
            random.shuffle(eligible_companies)
            target = random.randint(2, min(4, max(2, len(eligible_companies))))

            for company in eligible_companies[:target]:
                application, created = JobApplication.objects.get_or_create(
                    student=student,
                    company=company,
                    defaults={
                        'status': random.choices(status_pool, weights=status_weights, k=1)[0],
                        'remarks': 'Auto-generated demo application',
                    },
                )

                if created:
                    created_count += 1

                if application.status in ['selected', 'offer_accepted']:
                    Notification.objects.get_or_create(
                        user=student.user,
                        title='Application Status Updated',
                        message=f'Your application for {company.name} is now "{application.get_status_display()}".',
                    )

        self.stdout.write(self.style.SUCCESS(f'Applications created: {created_count}'))

    def _sync_student_placement_status(self, students):
        category_rank = {'mass': 1, 'core': 2, 'dream': 3}
        reverse_status = {1: 'placed_mass', 2: 'placed_core', 3: 'placed_dream'}

        for student in students:
            selected_apps = student.applications.filter(status__in=['selected', 'offer_accepted']).select_related('company')
            placed_count = selected_apps.count()

            if placed_count == 0:
                student.placement_status = 'unplaced'
                student.companies_placed = 0
                student.save(update_fields=['placement_status', 'companies_placed'])
                continue

            highest = 1
            for app in selected_apps:
                highest = max(highest, category_rank.get(app.company.category, 1))

            student.placement_status = reverse_status[highest]
            student.companies_placed = min(placed_count, 2)
            student.save(update_fields=['placement_status', 'companies_placed'])

    def _create_offcampus(self, students):
        rows = [
            ('Demo Freshworks', 'Associate Engineer', Decimal('8.25'), 'Chennai', 'selected'),
            ('Demo PayPal', 'Software Intern to FTE', Decimal('12.00'), 'Bengaluru', 'offer_accepted'),
            ('Demo Cognizant', 'Programmer Analyst', Decimal('4.50'), 'Coimbatore', 'applied'),
            ('Demo IBM', 'Application Developer', Decimal('6.75'), 'Pune', 'rejected'),
        ]

        created_count = 0
        for idx, student in enumerate(students[:8]):
            item = rows[idx % len(rows)]
            _, created = OffCampusPlacement.objects.get_or_create(
                student=student,
                company_name=item[0],
                job_role=item[1],
                defaults={
                    'ctc': item[2],
                    'location': item[3],
                    'status': item[4],
                    'application_date': date.today() - timedelta(days=idx * 3),
                    'remarks': 'Auto-generated off-campus demo record',
                },
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f'Off-campus records created: {created_count}'))

    def _create_notifications(self, students):
        created_count = 0
        for student in students[:10]:
            _, created = Notification.objects.get_or_create(
                user=student.user,
                title='Placement Drive Update',
                message='A new demo company drive has been added. Please check eligibility and apply.',
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f'Notifications created: {created_count}'))