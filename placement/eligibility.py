from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Company, Student


@login_required
def student_is_authenticated(user):
    return user.is_authenticated and user.user_type == 'student'


@login_required
@user_passes_test(student_is_authenticated)
def check_company_eligibility(request, company_id):
    """Check and display company eligibility for student"""
    from django.http import JsonResponse
    company = Company.objects.get(id=company_id)
    student = request.user.student_profile
    
    # Check each criterion
    checks = {
        '10th Percentage': student.tenth_percentage >= company.min_tenth,
        '12th Percentage': student.twelfth_percentage >= company.min_twelfth,
        'CGPA': student.cgpa >= company.min_cgpa,
        'Backlogs': student.current_backlogs <= company.max_backlogs,
        'Course': student.course in [c.strip() for c in company.eligible_courses.split(',')],
        'Branch': student.branch in [b.strip() for b in company.eligible_branches.split(',')],
        'Resume': bool(student.resume),
        'Category Eligible': student.can_apply_for_category(company.category),
    }
    
    # Provide detailed info
    details = {
        '10th Percentage': {
            'required': f">= {company.min_tenth}%",
            'actual': f"{student.tenth_percentage}%",
            'met': checks['10th Percentage']
        },
        '12th Percentage': {
            'required': f">= {company.min_twelfth}%",
            'actual': f"{student.twelfth_percentage}%",
            'met': checks['12th Percentage']
        },
        'CGPA': {
            'required': f">= {company.min_cgpa}",
            'actual': f"{student.cgpa}",
            'met': checks['CGPA']
        },
        'Backlogs': {
            'required': f"<= {company.max_backlogs}",
            'actual': f"{student.current_backlogs}",
            'met': checks['Backlogs']
        },
        'Course': {
            'required': company.eligible_courses,
            'actual': student.course,
            'met': checks['Course']
        },
        'Branch': {
            'required': company.eligible_branches,
            'actual': student.branch,
            'met': checks['Branch']
        },
        'Resume': {
            'required': 'Yes',
            'actual': 'Yes' if student.resume else 'No',
            'met': checks['Resume']
        },
        'Category': {
            'required': company.category,
            'actual': student.placement_status,
            'met': checks['Category Eligible']
        },
    }
    
    eligible = all(checks.values())
    
    return JsonResponse({
        'eligible': eligible,
        'checks': checks,
        'details': details
    })
