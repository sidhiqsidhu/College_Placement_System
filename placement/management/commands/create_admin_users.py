from django.core.management.base import BaseCommand
from placement.models import User

class Command(BaseCommand):
    help = 'Creates Placement Admin and College Management users'

    def handle(self, *args, **kwargs):
        # Create Placement Admin
        if not User.objects.filter(username='placement_admin').exists():
            placement_admin = User.objects.create_user(
                username='placement_admin',
                email='placement@college.edu',
                password='admin123',
                first_name='Placement',
                last_name='Officer',
                user_type='placement_admin',
                is_staff=True
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Created Placement Admin: {placement_admin.username}'))
        else:
            self.stdout.write(self.style.WARNING('Placement Admin already exists'))

        # Create College Management
        if not User.objects.filter(username='management').exists():
            college_mgmt = User.objects.create_user(
                username='management',
                email='management@college.edu',
                password='admin123',
                first_name='College',
                last_name='Management',
                user_type='college_management',
                is_staff=True
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Created College Management: {college_mgmt.username}'))
        else:
            self.stdout.write(self.style.WARNING('College Management already exists'))

        self.stdout.write(self.style.SUCCESS('\n=== Login Credentials ==='))
        self.stdout.write(self.style.SUCCESS('\nPlacement Admin:'))
        self.stdout.write('  Username: placement_admin')
        self.stdout.write('  Password: admin123')
        self.stdout.write(self.style.SUCCESS('\nCollege Management:'))
        self.stdout.write('  Username: management')
        self.stdout.write('  Password: admin123')
        self.stdout.write(self.style.WARNING('\nNote: Please change these passwords after first login!'))
