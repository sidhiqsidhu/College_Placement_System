"""
Script to create Placement Admin and College Management users
"""
from placement.models import User

# Create Placement Admin
placement_admin = User.objects.create_user(
    username='placement_admin',
    email='placement@college.edu',
    password='admin123',
    first_name='Placement',
    last_name='Officer',
    user_type='placement_admin',
    is_staff=True
)
print(f"✓ Created Placement Admin: {placement_admin.username}")

# Create College Management
college_mgmt = User.objects.create_user(
    username='management',
    email='management@college.edu',
    password='admin123',
    first_name='College',
    last_name='Management',
    user_type='college_management',
    is_staff=True
)
print(f"✓ Created College Management: {college_mgmt.username}")

print("\n=== Login Credentials ===")
print("\nPlacement Admin:")
print("  Username: placement_admin")
print("  Password: admin123")
print("\nCollege Management:")
print("  Username: management")
print("  Password: admin123")
print("\nNote: Please change these passwords after first login!")
