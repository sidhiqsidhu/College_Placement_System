from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Student, Company, JobApplication, OffCampusPlacement

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'user_type', 'first_name', 'last_name']
    list_filter = ['user_type', 'is_staff', 'is_active']
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email', 'phone')}),
        ('User Type', {'fields': ('user_type',)}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'email', 'first_name', 'last_name', 'phone', 'user_type'),
        }),
    )

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['usn', 'get_name', 'course', 'branch', 'section', 'cgpa', 'placement_status']
    list_filter = ['course', 'branch', 'section', 'placement_status']
    search_fields = ['usn', 'user__first_name', 'user__last_name', 'user__email']
    
    def get_name(self, obj):
        return obj.user.get_full_name()
    get_name.short_description = 'Name'

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'job_role', 'category', 'ctc', 'is_active', 'is_ongoing']
    list_filter = ['category', 'is_active', 'is_ongoing']
    search_fields = ['name', 'job_role']

@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ['student', 'company', 'status', 'applied_date']
    list_filter = ['status', 'applied_date']
    search_fields = ['student__usn', 'company__name']

@admin.register(OffCampusPlacement)
class OffCampusPlacementAdmin(admin.ModelAdmin):
    list_display = ['student', 'company_name', 'job_role', 'ctc', 'status']
    list_filter = ['status', 'application_date']
    search_fields = ['student__usn', 'company_name']
