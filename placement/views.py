from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q, Count, Case, When, IntegerField
import json
from django.utils import timezone
from django.http import JsonResponse
from django.core.mail import send_mail
from .models import User, Student, Company, JobApplication, OffCampusPlacement, Notification
from .forms import (StudentRegistrationForm, StudentProfileUpdateForm, LoginForm, 
                    CompanyForm, JobApplicationForm, OffCampusForm, OffCampusAdminForm)
from django.contrib.auth.forms import PasswordChangeForm
import json


# Helper functions for user type checking
def is_student(user):
    return user.is_authenticated and user.user_type == 'student'

def is_placement_admin(user):
    return user.is_authenticated and user.user_type == 'placement_admin'

def is_college_management(user):
    return user.is_authenticated and user.user_type == 'college_management'


def create_notification(user, title, message):
    Notification.objects.create(user=user, title=title, message=message)
    if user.email:
        send_mail(
            subject=title,
            message=message,
            from_email=None,
            recipient_list=[user.email],
            fail_silently=True,
        )


def get_application_stage_analytics(request):
    course = request.GET.get('course', '')
    branch = request.GET.get('branch', '')
    company_id = request.GET.get('company', '')
    stage = request.GET.get('stage', '')

    stage_filter_map = {
        'applied': 'applied',
        'waiting': 'shortlisted',
        'selected': 'selected',
        'rejected': 'rejected',
        'offer_accepted': 'offer_accepted',
    }

    applications = JobApplication.objects.select_related('student__user', 'company').order_by('-applied_date')

    if course:
        applications = applications.filter(student__course=course)
    if branch:
        applications = applications.filter(student__branch=branch)
    if company_id:
        applications = applications.filter(company_id=company_id)

    stage_counts = {
        'applied': applications.filter(status='applied').count(),
        'waiting': applications.filter(status='shortlisted').count(),
        'selected': applications.filter(status='selected').count(),
        'rejected': applications.filter(status='rejected').count(),
        'offer_accepted': applications.filter(status='offer_accepted').count(),
    }

    if stage in stage_filter_map:
        applications = applications.filter(status=stage_filter_map[stage])

    return {
        'application_stage_counts': stage_counts,
        'application_stage_counts_json': json.dumps(stage_counts),
        'application_stage_options': [
            ('applied', 'Applied'),
            ('waiting', 'Waiting'),
            ('selected', 'Selected'),
            ('rejected', 'Rejected'),
            ('offer_accepted', 'Offer Accepted'),
        ],
        'application_stage_total': sum(stage_counts.values()),
        'application_stage_rows': applications,
        'application_filter_courses': Student.COURSE_CHOICES,
        'application_filter_branches': Student.BRANCH_CHOICES,
        'application_filter_companies': Company.objects.filter(applications__isnull=False).distinct().order_by('name'),
        'selected_application_course': course,
        'selected_application_branch': branch,
        'selected_application_company': company_id,
        'selected_application_stage': stage,
    }


# Common Views
def home(request):
    if request.user.is_authenticated:
        if request.user.user_type == 'student':
            return redirect('student_dashboard')
        elif request.user.user_type == 'placement_admin':
            return redirect('admin_dashboard')
        elif request.user.user_type == 'college_management':
            return redirect('management_dashboard')
        else:
            # If user_type is not set or invalid, logout and redirect to login
            logout(request)
            messages.warning(request, 'Invalid user type. Please contact administrator.')
            return redirect('login')
    return redirect('login')


def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome {user.get_full_name()}!')
                return redirect('home')
        messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    
    return render(request, 'login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('login')


def student_register(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentRegistrationForm()
    
    return render(request, 'student_register.html', {'form': form})


def policy_view(request):
    return render(request, 'policy.html')


# Student Views
@login_required
@user_passes_test(is_student)
def student_dashboard(request):
    student = request.user.student_profile
    ongoing_companies = Company.objects.filter(is_ongoing=True, is_active=True)
    all_companies = Company.objects.filter(is_active=True)
    
    # Filter companies student is eligible for
    eligible_ongoing = [c for c in ongoing_companies if c.is_student_eligible(student)]
    
    # Get student's applications
    applications = JobApplication.objects.filter(student=student).select_related('company')
    
    context = {
        'student': student,
        'ongoing_companies': eligible_ongoing,
        'all_companies': all_companies,
        'applications': applications,
    }
    return render(request, 'student/dashboard.html', context)


@login_required
@user_passes_test(is_student)
def student_profile(request):
    student = request.user.student_profile
    
    if request.method == 'POST':
        form = StudentProfileUpdateForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            student = form.save()
            # Update user details
            user = student.user
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.email = form.cleaned_data['email']
            user.phone = form.cleaned_data['phone']
            user.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('student_profile')
    else:
        form = StudentProfileUpdateForm(instance=student)
    
    return render(request, 'student/profile.html', {'form': form, 'student': student})


@login_required
@user_passes_test(is_student)
def student_change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was successfully updated!')
            return redirect('student_profile')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'student/change_password.html', {'form': form})


@login_required
@user_passes_test(is_student)
def student_companies(request):
    student = request.user.student_profile
    companies = Company.objects.filter(is_active=True).order_by('-created_at')
    
    # Add eligibility flag to each company
    for company in companies:
        company.eligible = company.is_student_eligible(student)
        # Check if already applied
        company.applied = JobApplication.objects.filter(student=student, company=company).exists()
    
    return render(request, 'student/companies.html', {'companies': companies, 'student': student})


@login_required
@user_passes_test(is_student)
def apply_company(request, company_id):
    student = request.user.student_profile
    company = get_object_or_404(Company, id=company_id, is_active=True)

    if not student.resume:
        messages.error(request, 'Please upload your resume in your profile before applying.')
        return redirect('student_profile')
    
    # Check eligibility
    if not company.is_student_eligible(student):
        messages.error(request, 'You are not eligible for this company.')
        return redirect('student_companies')
    
    # Check if already applied
    if JobApplication.objects.filter(student=student, company=company).exists():
        messages.warning(request, 'You have already applied to this company.')
        return redirect('student_companies')
    
    # Check deadline
    if timezone.now() > company.registration_deadline:
        messages.error(request, 'Registration deadline has passed.')
        return redirect('student_companies')
    
    # Create application
    JobApplication.objects.create(student=student, company=company)
    create_notification(
        request.user,
        'Application Submitted',
        f'You have successfully applied to {company.name} for {company.job_role}.'
    )
    messages.success(request, f'Successfully applied to {company.name}!')
    return redirect('student_placements')


@login_required
@user_passes_test(is_student)
def student_placements(request):
    student = request.user.student_profile
    applications = JobApplication.objects.filter(student=student).select_related('company').order_by('-applied_date')
    
    return render(request, 'student/placements.html', {'applications': applications})


@login_required
@user_passes_test(is_student)
def student_offcampus(request):
    student = request.user.student_profile
    offcampus_list = OffCampusPlacement.objects.filter(student=student).order_by('-application_date')
    
    if request.method == 'POST':
        form = OffCampusForm(request.POST, request.FILES)
        if form.is_valid():
            offcampus = form.save(commit=False)
            offcampus.student = student
            offcampus.save()
            messages.success(request, 'Off-campus placement added successfully!')
            return redirect('student_offcampus')
    else:
        form = OffCampusForm()
    
    return render(request, 'student/offcampus.html', {'form': form, 'offcampus_list': offcampus_list})


@login_required
@user_passes_test(is_student)
def student_notifications(request):
    if request.method == 'POST':
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return redirect('student_notifications')

    notifications = Notification.objects.filter(user=request.user)
    return render(request, 'student/notifications.html', {'notifications': notifications})


@login_required
@user_passes_test(is_student)
def check_eligibility(request, company_id):
    """AJAX endpoint to check student eligibility for a company"""
    company = get_object_or_404(Company, id=company_id)
    student = request.user.student_profile
    
    # Check each criterion
    criteria = {
        '10th Percentage': {
            'required': company.min_tenth,
            'actual': student.tenth_percentage,
            'met': student.tenth_percentage >= company.min_tenth,
            'display': f"{student.tenth_percentage}% (required: {company.min_tenth}%)"
        },
        '12th Percentage': {
            'required': company.min_twelfth,
            'actual': student.twelfth_percentage,
            'met': student.twelfth_percentage >= company.min_twelfth,
            'display': f"{student.twelfth_percentage}% (required: {company.min_twelfth}%)"
        },
        'CGPA': {
            'required': company.min_cgpa,
            'actual': student.cgpa,
            'met': student.cgpa >= company.min_cgpa,
            'display': f"{student.cgpa} (required: {company.min_cgpa})"
        },
        'Backlogs': {
            'required': company.max_backlogs,
            'actual': student.current_backlogs,
            'met': student.current_backlogs <= company.max_backlogs,
            'display': f"{student.current_backlogs} (max allowed: {company.max_backlogs})"
        },
        'Course': {
            'met': student.course in [c.strip() for c in company.eligible_courses.split(',')],
            'display': f"Your course: {student.course} (eligible: {company.eligible_courses})"
        },
        'Branch': {
            'met': student.branch in [b.strip() for b in company.eligible_branches.split(',')],
            'display': f"Your branch: {student.branch} (eligible: {company.eligible_branches})"
        },
        'Resume': {
            'met': bool(student.resume),
            'display': 'Resume uploaded' if student.resume else 'Resume not uploaded'
        },
        'Category Eligibility': {
            'met': student.can_apply_for_category(company.category),
            'display': f"Category: {company.category} (your status: {student.placement_status})"
        },
    }
    
    eligible = all(c['met'] for c in criteria.values())
    
    return JsonResponse({
        'eligible': eligible,
        'company_name': company.name,
        'criteria': criteria
    })


# Placement Admin Views
@login_required
@user_passes_test(is_placement_admin)
def admin_dashboard(request):
    ongoing_companies = Company.objects.filter(is_ongoing=True, is_active=True)
    all_companies = Company.objects.filter(is_active=True)
    total_students = Student.objects.count()
    placed_students = Student.objects.exclude(placement_status='unplaced').count()
    
    context = {
        'ongoing_companies': ongoing_companies,
        'all_companies': all_companies,
        'total_students': total_students,
        'placed_students': placed_students,
    }
    return render(request, 'admin/dashboard.html', context)


@login_required
@user_passes_test(is_placement_admin)
def admin_placements(request):
    course = request.GET.get('course', '')
    branch = request.GET.get('branch', '')
    section = request.GET.get('section', '')
    usn = request.GET.get('usn', '')
    status = request.GET.get('status', '')
    
    students = Student.objects.all()
    
    if course:
        students = students.filter(course=course)
    if branch:
        students = students.filter(branch=branch)
    if section:
        students = students.filter(section=section)
    if usn:
        students = students.filter(usn__icontains=usn)
    if status:
        students = students.filter(placement_status=status)
    
    students = students.select_related('user').prefetch_related('applications__company')
    
    context = {
        'students': students,
        'courses': Student.COURSE_CHOICES,
        'branches': Student.BRANCH_CHOICES,
        'sections': Student.SECTION_CHOICES,
        'statuses': Student.STATUS_CHOICES,
    }
    return render(request, 'admin/placements.html', context)


@login_required
@user_passes_test(is_placement_admin)
def admin_student_detail(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    applications = JobApplication.objects.filter(student=student).select_related('company')
    
    return render(request, 'admin/student_detail.html', {'student': student, 'applications': applications})


@login_required
@user_passes_test(is_placement_admin)
def admin_update_application(request, application_id):
    application = get_object_or_404(JobApplication, id=application_id)
    old_status = application.status
    
    if request.method == 'POST':
        form = JobApplicationForm(request.POST, request.FILES, instance=application)
        if form.is_valid():
            application = form.save()

            if old_status != application.status:
                create_notification(
                    application.student.user,
                    'Application Status Updated',
                    f'Your application for {application.company.name} is now "{application.get_status_display()}".'
                )
            
            # Update student placement status if selected
            if application.status == 'selected' or application.status == 'offer_accepted':
                student = application.student
                company = application.company
                student.companies_placed += 1
                student.placement_status = f'placed_{company.category}'
                student.save()
            
            messages.success(request, 'Application updated successfully!')
            return redirect('admin_placements')
    else:
        form = JobApplicationForm(instance=application)
    
    return render(request, 'admin/update_application.html', {'form': form, 'application': application})


@login_required
@user_passes_test(is_placement_admin)
def admin_companies(request):
    companies = Company.objects.all().order_by('-created_at')
    return render(request, 'admin/companies.html', {'companies': companies})


@login_required
@user_passes_test(is_placement_admin)
def admin_add_company(request):
    if request.method == 'POST':
        form = CompanyForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Company added successfully!')
            return redirect('admin_companies')
    else:
        form = CompanyForm()
    
    return render(request, 'admin/add_company.html', {'form': form})


@login_required
@user_passes_test(is_placement_admin)
def admin_edit_company(request, company_id):
    company = get_object_or_404(Company, id=company_id)
    
    if request.method == 'POST':
        form = CompanyForm(request.POST, instance=company)
        if form.is_valid():
            form.save()
            messages.success(request, 'Company updated successfully!')
            return redirect('admin_companies')
    else:
        form = CompanyForm(instance=company)
    
    return render(request, 'admin/edit_company.html', {'form': form, 'company': company})


@login_required
@user_passes_test(is_placement_admin)
def admin_delete_company(request, company_id):
    company = get_object_or_404(Company, id=company_id)
    company.delete()
    messages.success(request, 'Company deleted successfully!')
    return redirect('admin_companies')


@login_required
@user_passes_test(is_placement_admin)
def admin_offcampus(request):
    course = request.GET.get('course', '')
    branch = request.GET.get('branch', '')
    section = request.GET.get('section', '')
    usn = request.GET.get('usn', '')
    status = request.GET.get('status', '')
    
    offcampus_list = OffCampusPlacement.objects.all().select_related('student__user')
    
    if course:
        offcampus_list = offcampus_list.filter(student__course=course)
    if branch:
        offcampus_list = offcampus_list.filter(student__branch=branch)
    if section:
        offcampus_list = offcampus_list.filter(student__section=section)
    if usn:
        offcampus_list = offcampus_list.filter(student__usn__icontains=usn)
    if status:
        offcampus_list = offcampus_list.filter(status=status)
    
    context = {
        'offcampus_list': offcampus_list,
        'courses': Student.COURSE_CHOICES,
        'branches': Student.BRANCH_CHOICES,
        'sections': Student.SECTION_CHOICES,
        'statuses': OffCampusPlacement.STATUS_CHOICES,
    }
    return render(request, 'admin/offcampus.html', context)


@login_required
@user_passes_test(is_placement_admin)
def admin_add_offcampus(request):
    if request.method == 'POST':
        form = OffCampusAdminForm(request.POST, request.FILES)
        if form.is_valid():
            usn = form.cleaned_data.pop('usn')
            try:
                student = Student.objects.get(usn=usn)
                offcampus = form.save(commit=False)
                offcampus.student = student
                offcampus.save()
                messages.success(request, 'Off-campus placement added successfully!')
                return redirect('admin_offcampus')
            except Student.DoesNotExist:
                messages.error(request, f'Student with USN {usn} not found.')
    else:
        form = OffCampusAdminForm()
    
    return render(request, 'admin/add_offcampus.html', {'form': form})


@login_required
@user_passes_test(is_placement_admin)
def admin_statistics(request):
    # Get statistics by branch
    branch_stats = Student.objects.values('branch').annotate(
        total=Count('id'),
        placed=Count(Case(When(~Q(placement_status='unplaced'), then=1), output_field=IntegerField()))
    )
    
    # Category-wise placements
    category_stats = {
        'mass': Student.objects.filter(placement_status='placed_mass').count(),
        'core': Student.objects.filter(placement_status='placed_core').count(),
        'dream': Student.objects.filter(placement_status='placed_dream').count(),
    }
    
    # Company-wise placements
    company_stats = Company.objects.annotate(
        placed_count=Count('applications', filter=Q(applications__status__in=['selected', 'offer_accepted']))
    ).order_by('-placed_count')
    
    branch_stats_list = list(branch_stats)
    application_analytics = get_application_stage_analytics(request)
    context = {
        'branch_stats': branch_stats_list,
        'branch_stats_json': json.dumps(branch_stats_list),
        'category_stats': category_stats,
        'category_stats_json': json.dumps(category_stats),
        'company_stats': company_stats,
        **application_analytics,
    }
    return render(request, 'admin/statistics.html', context)


# College Management Views
@login_required
@user_passes_test(is_college_management)
def management_dashboard(request):
    ongoing_companies = Company.objects.filter(is_ongoing=True, is_active=True)
    all_companies = Company.objects.filter(is_active=True)
    total_students = Student.objects.count()
    placed_students = Student.objects.exclude(placement_status='unplaced').count()
    
    context = {
        'ongoing_companies': ongoing_companies,
        'all_companies': all_companies,
        'total_students': total_students,
        'placed_students': placed_students,
    }
    return render(request, 'management/dashboard.html', context)


@login_required
@user_passes_test(is_college_management)
def management_students(request):
    course = request.GET.get('course', '')
    branch = request.GET.get('branch', '')
    section = request.GET.get('section', '')
    usn = request.GET.get('usn', '')
    
    students = Student.objects.all()
    
    if course:
        students = students.filter(course=course)
    if branch:
        students = students.filter(branch=branch)
    if section:
        students = students.filter(section=section)
    if usn:
        students = students.filter(usn__icontains=usn)
    
    students = students.select_related('user')
    
    context = {
        'students': students,
        'courses': Student.COURSE_CHOICES,
        'branches': Student.BRANCH_CHOICES,
        'sections': Student.SECTION_CHOICES,
    }
    return render(request, 'management/students.html', context)


@login_required
@user_passes_test(is_college_management)
def management_student_detail(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    applications = JobApplication.objects.filter(student=student).select_related('company')
    
    return render(request, 'management/student_detail.html', {'student': student, 'applications': applications})


@login_required
@user_passes_test(is_college_management)
def management_statistics(request):
    # Get statistics by branch
    branch_stats = Student.objects.values('branch').annotate(
        total=Count('id'),
        placed=Count(Case(When(~Q(placement_status='unplaced'), then=1), output_field=IntegerField()))
    )
    
    # Category-wise placements
    category_stats = {
        'mass': Student.objects.filter(placement_status='placed_mass').count(),
        'core': Student.objects.filter(placement_status='placed_core').count(),
        'dream': Student.objects.filter(placement_status='placed_dream').count(),
    }
    
    # Company-wise placements
    company_stats = Company.objects.annotate(
        placed_count=Count('applications', filter=Q(applications__status__in=['selected', 'offer_accepted']))
    ).order_by('-placed_count')

    branch_stats_list = list(branch_stats)
    application_analytics = get_application_stage_analytics(request)
    context = {
        'branch_stats': branch_stats_list,
        'branch_stats_json': json.dumps(branch_stats_list),
        'category_stats': category_stats,
        'category_stats_json': json.dumps(category_stats),
        'company_stats': company_stats,
        **application_analytics,
    }
    return render(request, 'management/statistics.html', context)


@login_required
@user_passes_test(is_college_management)
def management_offcampus(request):
    course = request.GET.get('course', '')
    branch = request.GET.get('branch', '')
    section = request.GET.get('section', '')
    usn = request.GET.get('usn', '')
    status = request.GET.get('status', '')
    
    # Only show off-campus placements where student is placed
    offcampus_list = OffCampusPlacement.objects.filter(
        status__in=['selected', 'offer_accepted']
    ).select_related('student__user')
    
    if course:
        offcampus_list = offcampus_list.filter(student__course=course)
    if branch:
        offcampus_list = offcampus_list.filter(student__branch=branch)
    if section:
        offcampus_list = offcampus_list.filter(student__section=section)
    if usn:
        offcampus_list = offcampus_list.filter(student__usn__icontains=usn)
    if status:
        offcampus_list = offcampus_list.filter(status=status)
    
    context = {
        'offcampus_list': offcampus_list,
        'courses': Student.COURSE_CHOICES,
        'branches': Student.BRANCH_CHOICES,
        'sections': Student.SECTION_CHOICES,
        'statuses': OffCampusPlacement.STATUS_CHOICES,
    }
    return render(request, 'management/offcampus.html', context)
