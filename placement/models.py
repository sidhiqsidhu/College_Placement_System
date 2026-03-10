from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator

# Custom User Model
class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('student', 'Student'),
        ('placement_admin', 'Placement Admin'),
        ('college_management', 'College Management'),
    )
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES)
    phone = models.CharField(max_length=15, blank=True, null=True)
    
    class Meta:
        db_table = 'users'


# Student Model
class Student(models.Model):
    COURSE_CHOICES = (
        ('BTech', 'B.Tech'),
        ('MTech', 'M.Tech'),
        ('BCA', 'BCA'),
        ('MCA', 'MCA'),
    )
    
    BRANCH_CHOICES = (
        ('CSE', 'Computer Science Engineering'),
        ('ECE', 'Electronics and Communication Engineering'),
        ('EEE', 'Electrical and Electronics Engineering'),
        ('MECH', 'Mechanical Engineering'),
        ('CIVIL', 'Civil Engineering'),
        ('IT', 'Information Technology'),
    )
    
    SECTION_CHOICES = (
        ('A', 'Section A'),
        ('B', 'Section B'),
        ('C', 'Section C'),
    )
    
    STATUS_CHOICES = (
        ('unplaced', 'Unplaced'),
        ('placed_mass', 'Placed - Mass'),
        ('placed_core', 'Placed - Core'),
        ('placed_dream', 'Placed - Dream'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    usn = models.CharField(max_length=20, unique=True)
    course = models.CharField(max_length=10, choices=COURSE_CHOICES)
    branch = models.CharField(max_length=10, choices=BRANCH_CHOICES)
    section = models.CharField(max_length=1, choices=SECTION_CHOICES)
    
    # Academic Details
    tenth_percentage = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    twelfth_percentage = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    cgpa = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(10)])
    current_backlogs = models.IntegerField(default=0)
    
    # Personal Details
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=(('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')))
    address = models.TextField()
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    
    # Placement Status
    placement_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='unplaced')
    companies_placed = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'students'
        ordering = ['usn']
    
    def __str__(self):
        return f"{self.usn} - {self.user.get_full_name()}"
    
    def can_apply_for_category(self, category):
        """Check if student can apply for a given category"""
        if self.companies_placed >= 2:
            return False
        
        category_hierarchy = {'mass': 1, 'core': 2, 'dream': 3}
        
        if self.placement_status == 'unplaced':
            return True
        elif 'placed_' in self.placement_status:
            current_category = self.placement_status.split('_')[1]
            return category_hierarchy[category] > category_hierarchy[current_category]
        
        return True


# Company Model
class Company(models.Model):
    CATEGORY_CHOICES = (
        ('mass', 'Mass'),
        ('core', 'Core'),
        ('dream', 'Dream'),
    )
    
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES)
    description = models.TextField()
    website = models.URLField(blank=True, null=True)
    
    # Job Details
    job_role = models.CharField(max_length=200)
    job_description = models.TextField()
    ctc = models.DecimalField(max_digits=10, decimal_places=2, help_text='CTC in LPA')
    job_location = models.CharField(max_length=200)
    
    # Eligibility Criteria
    min_tenth = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    min_twelfth = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    min_cgpa = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(10)])
    max_backlogs = models.IntegerField(default=0)
    eligible_courses = models.CharField(max_length=200, help_text='Comma separated: BTech,MTech')
    eligible_branches = models.CharField(max_length=200, help_text='Comma separated: CSE,ECE,IT')
    
    # Important Dates
    registration_deadline = models.DateTimeField()
    exam_date = models.DateTimeField(blank=True, null=True)
    interview_date = models.DateTimeField(blank=True, null=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_ongoing = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'companies'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.job_role}"
    
    def is_student_eligible(self, student):
        """Check if student meets company criteria"""
        # Check academic criteria
        if student.tenth_percentage < self.min_tenth:
            return False
        if student.twelfth_percentage < self.min_twelfth:
            return False
        if student.cgpa < self.min_cgpa:
            return False
        if student.current_backlogs > self.max_backlogs:
            return False
        
        # Check course and branch
        eligible_courses = [c.strip() for c in self.eligible_courses.split(',')]
        eligible_branches = [b.strip() for b in self.eligible_branches.split(',')]
        
        if student.course not in eligible_courses:
            return False
        if student.branch not in eligible_branches:
            return False
        
        # Check category eligibility
        return student.can_apply_for_category(self.category)


# Job Application Model
class JobApplication(models.Model):
    STATUS_CHOICES = (
        ('applied', 'Applied'),
        ('shortlisted', 'Shortlisted'),
        ('selected', 'Selected'),
        ('rejected', 'Rejected'),
        ('offer_accepted', 'Offer Accepted'),
    )
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='applications')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    offer_letter = models.FileField(upload_to='offer_letters/', blank=True, null=True)
    applied_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    remarks = models.TextField(blank=True, null=True)
    
    class Meta:
        db_table = 'job_applications'
        unique_together = ['student', 'company']
        ordering = ['-applied_date']
    
    def __str__(self):
        return f"{self.student.usn} - {self.company.name} - {self.status}"


# Off-Campus Placement Model
class OffCampusPlacement(models.Model):
    STATUS_CHOICES = (
        ('applied', 'Applied'),
        ('selected', 'Selected'),
        ('rejected', 'Rejected'),
        ('offer_accepted', 'Offer Accepted'),
    )
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='offcampus_placements')
    company_name = models.CharField(max_length=200)
    job_role = models.CharField(max_length=200)
    ctc = models.DecimalField(max_digits=10, decimal_places=2, help_text='CTC in LPA')
    location = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    application_date = models.DateField()
    offer_letter = models.FileField(upload_to='offcampus_offers/', blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'offcampus_placements'
        ordering = ['-application_date']
    
    def __str__(self):
        return f"{self.student.usn} - {self.company_name} - {self.status}"


# Notification Model
class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"
