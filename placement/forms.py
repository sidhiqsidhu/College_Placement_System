from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, Student, Company, JobApplication, OffCampusPlacement

class StudentRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=15, required=True)
    
    # Student specific fields
    usn = forms.CharField(max_length=20, required=True, label='USN')
    course = forms.ChoiceField(choices=Student.COURSE_CHOICES, required=True)
    branch = forms.ChoiceField(choices=Student.BRANCH_CHOICES, required=True)
    section = forms.ChoiceField(choices=Student.SECTION_CHOICES, required=True)
    
    tenth_percentage = forms.FloatField(min_value=0, max_value=100, required=True, label='10th Percentage')
    twelfth_percentage = forms.FloatField(min_value=0, max_value=100, required=True, label='12th Percentage')
    cgpa = forms.FloatField(min_value=0, max_value=10, required=True, label='CGPA')
    current_backlogs = forms.IntegerField(min_value=0, required=True, initial=0, label='Current Backlogs')
    
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=True)
    gender = forms.ChoiceField(choices=(('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')), required=True)
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=True)
    resume = forms.FileField(required=False)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'phone', 'password1', 'password2']
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = 'student'
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.phone = self.cleaned_data['phone']
        
        if commit:
            user.save()
            # Create student profile
            Student.objects.create(
                user=user,
                usn=self.cleaned_data['usn'],
                course=self.cleaned_data['course'],
                branch=self.cleaned_data['branch'],
                section=self.cleaned_data['section'],
                tenth_percentage=self.cleaned_data['tenth_percentage'],
                twelfth_percentage=self.cleaned_data['twelfth_percentage'],
                cgpa=self.cleaned_data['cgpa'],
                current_backlogs=self.cleaned_data['current_backlogs'],
                date_of_birth=self.cleaned_data['date_of_birth'],
                gender=self.cleaned_data['gender'],
                address=self.cleaned_data['address'],
                resume=self.cleaned_data.get('resume'),
            )
        return user


class StudentProfileUpdateForm(forms.ModelForm):
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=15, required=True)
    
    class Meta:
        model = Student
        fields = ['tenth_percentage', 'twelfth_percentage', 'cgpa', 'current_backlogs', 
                  'date_of_birth', 'gender', 'address', 'resume']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email
            self.fields['phone'].initial = self.instance.user.phone


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username or Email'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ['name', 'category', 'description', 'website', 'job_role', 'job_description', 
                  'ctc', 'job_location', 'min_tenth', 'min_twelfth', 'min_cgpa', 'max_backlogs',
                  'eligible_courses', 'eligible_branches', 'registration_deadline', 
                  'exam_date', 'interview_date', 'is_active', 'is_ongoing']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'job_description': forms.Textarea(attrs={'rows': 4}),
            'registration_deadline': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'exam_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'interview_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }
        help_texts = {
            'eligible_courses': 'Comma separated (e.g., BTech,MTech,BCA)',
            'eligible_branches': 'Comma separated (e.g., CSE,ECE,IT)',
        }


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ['status', 'offer_letter', 'remarks']
        widgets = {
            'remarks': forms.Textarea(attrs={'rows': 3}),
        }


class OffCampusForm(forms.ModelForm):
    class Meta:
        model = OffCampusPlacement
        fields = ['company_name', 'job_role', 'ctc', 'location', 'status', 
                  'application_date', 'offer_letter', 'remarks']
        widgets = {
            'application_date': forms.DateInput(attrs={'type': 'date'}),
            'remarks': forms.Textarea(attrs={'rows': 3}),
        }


class OffCampusAdminForm(forms.ModelForm):
    usn = forms.CharField(max_length=20, required=True, label='Student USN')
    
    class Meta:
        model = OffCampusPlacement
        fields = ['company_name', 'job_role', 'ctc', 'location', 'status', 
                  'application_date', 'offer_letter', 'remarks']
        widgets = {
            'application_date': forms.DateInput(attrs={'type': 'date'}),
            'remarks': forms.Textarea(attrs={'rows': 3}),
        }
