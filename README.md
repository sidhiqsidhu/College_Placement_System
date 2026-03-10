# College Placement System

A comprehensive web-based placement management system built with Django for managing college placement activities, student applications, and company recruitments.

## Features

### Student Module
- User registration with personal and academic details
- Profile management
- View and apply to company recruitments
- Track application status
- Manage off-campus placements
- View placement policy

### Placement Admin Module
- Manage company recruitments
- Add, update, and delete companies
- View and manage student applications
- Update placement status and upload offer letters
- Manage off-campus placements
- View placement statistics with graphical representations
- Branch-wise and category-wise analysis

### College Management Module
- View all company recruitments
- Search and view student details
- View placement statistics and reports
- Monitor off-campus placements
- Access to comprehensive analytics

## Technology Stack

- **Backend:** Django 4.2
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5
- **Database:** MySQL
- **Charts:** Chart.js
- **Icons:** Font Awesome 6

## Installation

### Prerequisites
- Python 3.8 or higher
- MySQL Server
- pip (Python package manager)

### Setup Instructions

1. **Clone or extract the project**
   ```bash
   cd "d:\College Project"
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure MySQL Database**
   - Create a MySQL database named `placement_db`
   - Update database credentials in `placement_system/settings.py`:
     ```python
     DATABASES = {
         'default': {
             'ENGINE': 'django.db.backends.mysql',
             'NAME': 'placement_db',
             'USER': 'root',
             'PASSWORD': 'your_password',  # Update this
             'HOST': 'localhost',
             'PORT': '3306',
         }
     }
     ```

5. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser (admin)**
   ```bash
   python manage.py createsuperuser
   ```

7. **Create media and static directories**
   ```bash
   mkdir media
   mkdir media\offer_letters
   mkdir media\offcampus_offers
   ```

8. **Collect static files**
   ```bash
   python manage.py collectstatic
   ```

9. **Run the development server**
   ```bash
   python manage.py runserver
   ```

10. **Access the application**
    - Open browser and go to: `http://127.0.0.1:8000/`
    - Admin panel: `http://127.0.0.1:8000/admin/`

## Initial Setup

### Creating Admin Users

After running the server, you need to create users for Placement Admin and College Management:

1. Go to admin panel: `http://127.0.0.1:8000/admin/`
2. Login with superuser credentials
3. Navigate to Users
4. Create new users with:
   - For Placement Admin: Set `user_type` to `placement_admin`
   - For College Management: Set `user_type` to `college_management`

### Student Registration

Students can register directly from the login page:
1. Go to `http://127.0.0.1:8000/`
2. Click on "Register as Student"
3. Fill in all required details
4. Submit the form

## Usage

### Placement Categories

The system supports three categories:
- **Mass:** General recruitment drives
- **Core:** Core domain specific roles
- **Dream:** Premium companies with high packages

### Placement Rules

1. If placed in a higher category, cannot apply for lower categories
2. Maximum 2 on-campus placements allowed
3. Students must meet eligibility criteria (10th%, 12th%, CGPA, Backlogs)
4. Applications must be submitted before deadline

### Deadline Reminder Notifications

Send reminder emails and in-app notifications to eligible students for upcoming deadlines:

```bash
python manage.py send_deadline_notifications
```

To change the reminder window (in hours):

```bash
python manage.py send_deadline_notifications --hours 48
```

## Project Structure

```
College Project/
├── placement_system/          # Main project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── placement/                 # Main app
│   ├── models.py             # Database models
│   ├── views.py              # View functions
│   ├── forms.py              # Forms
│   ├── urls.py               # URL routing
│   └── admin.py              # Admin configuration
├── templates/                 # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── student/
│   ├── admin/
│   └── management/
├── static/                    # Static files
│   ├── css/
│   └── js/
├── media/                     # User uploaded files
├── manage.py
└── requirements.txt
```

## Database Models

- **User:** Custom user model with role-based access
- **Student:** Student profile and academic details
- **Company:** Company and job details
- **JobApplication:** Student job applications
- **OffCampusPlacement:** Off-campus placement records

## Features in Detail

### For Students
- Dashboard with ongoing recruitments
- Eligibility checking before application
- Application tracking
- Off-campus placement management
- Profile updates

### For Placement Admin
- Complete student management
- Company CRUD operations
- Application status updates
- Offer letter uploads
- Statistics and analytics
- Export functionality

### For College Management
- Read-only access to placement data
- Comprehensive reports
- Student search and filtering
- Statistical analysis
- Performance tracking

## Security Features

- User authentication required for all modules
- Role-based access control
- CSRF protection
- Password hashing
- Session management

## Future Enhancements

- Email notifications
- SMS alerts
- Resume upload
- Interview scheduling
- Aptitude test integration
- Company portal
- Mobile app

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check MySQL service is running
   - Verify database credentials in settings.py

2. **Static Files Not Loading**
   - Run `python manage.py collectstatic`
   - Check STATIC_URL and STATIC_ROOT in settings.py

3. **Migration Errors**
   - Delete migrations folder (except __init__.py)
   - Run `python manage.py makemigrations` again

## Support

For issues and questions, please refer to:
- Django Documentation: https://docs.djangoproject.com/
- Project documentation in the docs folder

## License

This project is developed for educational purposes.

## Contributors

- College Placement System Development Team

## Acknowledgments

- Django Framework
- Bootstrap Team
- Chart.js Team
- Font Awesome

---

**Note:** This is a college project. Please update the SECRET_KEY in settings.py before deploying to production.
