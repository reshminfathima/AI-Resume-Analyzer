from django import forms


JOB_ROLE_CHOICES = [
    ('', '-- Select Role --'),
    ('Python Full Stack Developer', 'Python Full Stack Developer'),
    ('Backend Developer', 'Backend Developer'),
    ('Frontend Developer', 'Frontend Developer'),
    ('Data Analyst', 'Data Analyst'),
    ('Machine Learning Engineer', 'Machine Learning Engineer'),
    ('AI Engineer', 'AI Engineer'),
    ('Data Scientist', 'Data Scientist'),
    ('Business Intelligence Analyst', 'Business Intelligence Analyst'),
    ('HR Executive', 'HR Executive'),
    ('Process Associate', 'Process Associate'),
    ('Teacher', 'Teacher'),
    ('Accountant', 'Accountant'),
    ('Digital Marketing Executive', 'Digital Marketing Executive'),
    ('Customer Support Executive', 'Customer Support Executive'),
    ('Custom / Other Role', 'Custom / Other Role'),
]


class ResumeUploadForm(forms.Form):
    job_role = forms.ChoiceField(
        label='Target job role',
        choices=JOB_ROLE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select form-select-lg'}),
    )
    custom_role_name = forms.CharField(
        label='Custom role name',
        required=False,
        widget=forms.TextInput(
            attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Example: Java Developer',
            }
        ),
    )
    resume = forms.FileField(
        label='PDF resume',
        widget=forms.ClearableFileInput(
            attrs={
                'class': 'form-control form-control-lg',
                'accept': '.pdf,application/pdf',
            }
        ),
    )
    job_description = forms.CharField(
        label='Job description',
        required=False,
        widget=forms.Textarea(
            attrs={
                'class': 'form-control',
                'rows': 7,
                'placeholder': 'Paste the target job description here',
            }
        ),
    )

    def clean_resume(self):
        resume = self.cleaned_data['resume']
        content_type = getattr(resume, 'content_type', '')

        if content_type and content_type != 'application/pdf':
            raise forms.ValidationError('Please upload a PDF resume.')

        if not resume.name.lower().endswith('.pdf'):
            raise forms.ValidationError('Only PDF files are supported.')

        return resume

    def clean(self):
        cleaned_data = super().clean()
        job_role = cleaned_data.get('job_role')
        custom_role_name = cleaned_data.get('custom_role_name', '').strip()
        job_description = cleaned_data.get('job_description', '').strip()

        if not job_role and not custom_role_name and not job_description:
            self.add_error(
                'job_role',
                'Please select a role or enter a job description.',
            )

        if job_role == 'Custom / Other Role' and not custom_role_name:
            self.add_error(
                'custom_role_name',
                'Please enter a custom role name.',
            )

        return cleaned_data
