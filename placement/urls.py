from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Common URLs
    path('', views.home, name='home'),
    path('login/', views.user_login, name='login'),
    path(
        'forgot-password/',
        auth_views.PasswordResetView.as_view(
            template_name='registration/password_reset_form.html',
            email_template_name='registration/password_reset_email.html',
            subject_template_name='registration/password_reset_subject.txt',
        ),
        name='password_reset'
    ),
    path(
        'forgot-password/sent/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='registration/password_reset_done.html',
        ),
        name='password_reset_done'
    ),
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='registration/password_reset_confirm.html',
        ),
        name='password_reset_confirm'
    ),
    path(
        'reset/complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='registration/password_reset_complete.html',
        ),
        name='password_reset_complete'
    ),
    path('logout/', views.user_logout, name='logout'),
    path('register/', views.student_register, name='student_register'),
    path('policy/', views.policy_view, name='policy'),
    
    # Student URLs
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/profile/', views.student_profile, name='student_profile'),
    path('student/change-password/', views.student_change_password, name='student_change_password'),
    path('student/companies/', views.student_companies, name='student_companies'),
    path('student/apply/<int:company_id>/', views.apply_company, name='apply_company'),
    path('student/check-eligibility/<int:company_id>/', views.check_eligibility, name='check_eligibility'),
    path('student/placements/', views.student_placements, name='student_placements'),
    path('student/offcampus/', views.student_offcampus, name='student_offcampus'),
    path('student/notifications/', views.student_notifications, name='student_notifications'),
    
    # Placement Admin URLs
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/placements/', views.admin_placements, name='admin_placements'),
    path('admin/student/<int:student_id>/', views.admin_student_detail, name='admin_student_detail'),
    path('admin/application/<int:application_id>/update/', views.admin_update_application, name='admin_update_application'),
    path('admin/companies/', views.admin_companies, name='admin_companies'),
    path('admin/company/add/', views.admin_add_company, name='admin_add_company'),
    path('admin/company/<int:company_id>/edit/', views.admin_edit_company, name='admin_edit_company'),
    path('admin/company/<int:company_id>/delete/', views.admin_delete_company, name='admin_delete_company'),
    path('admin/offcampus/', views.admin_offcampus, name='admin_offcampus'),
    path('admin/offcampus/add/', views.admin_add_offcampus, name='admin_add_offcampus'),
    path('admin/statistics/', views.admin_statistics, name='admin_statistics'),
    
    # College Management URLs
    path('management/dashboard/', views.management_dashboard, name='management_dashboard'),
    path('management/students/', views.management_students, name='management_students'),
    path('management/student/<int:student_id>/', views.management_student_detail, name='management_student_detail'),
    path('management/statistics/', views.management_statistics, name='management_statistics'),
    path('management/offcampus/', views.management_offcampus, name='management_offcampus'),
]
