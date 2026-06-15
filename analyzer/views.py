from pathlib import Path
import re

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.shortcuts import redirect, render
from PyPDF2 import PdfReader

from .forms import ResumeUploadForm


ROLE_SKILLS = {
    'Python Full Stack Developer': [
        'Python',
        'Django',
        'HTML',
        'CSS',
        'JavaScript',
        'Bootstrap',
        'SQL',
        'MongoDB',
        'Git',
        'REST APIs',
    ],
    'Data Analyst': [
        'SQL',
        'Excel',
        'Power BI',
        'Python',
        'Pandas',
        'Statistics',
        'Data Visualization',
        'Dashboard Development',
    ],
    'Machine Learning Engineer': [
        'Python',
        'NumPy',
        'Pandas',
        'Scikit-learn',
        'Machine Learning',
        'Deep Learning',
        'Model Training',
        'Data Preprocessing',
    ],
    'Frontend Developer': [
        'HTML',
        'CSS',
        'JavaScript',
        'Bootstrap',
        'React',
        'TypeScript',
        'Redux',
        'Next.js',
        'Git',
        'API Integration',
    ],
    'Backend Developer': [
        'Python',
        'Django',
        'SQL',
        'MongoDB',
        'Docker',
        'AWS',
        'CI/CD',
        'Git',
        'REST APIs',
        'Microservices',
    ],
    'AR Analyst': [
        'Medical Billing',
        'Revenue Cycle Management',
        'RCM',
        'AR Calling',
        'Insurance Eligibility Verification',
        'Denial Management',
        'HIPAA Compliance',
        'Microsoft Excel',
        'Communication Skills',
    ],
    'AI Engineer': [
        'Python',
        'Machine Learning',
        'Deep Learning',
        'Natural Language Processing',
        'TensorFlow',
        'PyTorch',
        'LangChain',
        'Vector Database',
        'API Integration',
    ],
    'Data Scientist': [
        'Python',
        'SQL',
        'Machine Learning',
        'Statistics',
        'Pandas',
        'NumPy',
        'Scikit-learn',
        'Data Visualization',
        'Jupyter',
    ],
    'Business Intelligence Analyst': [
        'SQL',
        'Power BI',
        'Tableau',
        'Microsoft Excel',
        'Data Visualization',
        'Dashboard Development',
        'Reporting',
        'ETL',
        'Business Analysis',
    ],
    'HR Executive': [
        'Recruitment',
        'Interviewing',
        'Employee Relations',
        'Payroll',
        'Communication Skills',
        'MS Excel',
    ],
    'Process Associate': [
        'Data Entry',
        'Process Documentation',
        'MS Office',
        'Quality Check',
        'Customer Service',
        'Reporting',
        'Communication Skills',
        'Operations',
    ],
    'Teacher': [
        'Lesson Planning',
        'Classroom Management',
        'Subject Knowledge',
        'Student Assessment',
        'Communication Skills',
    ],
    'Accountant': [
        'Accounting',
        'Tally',
        'GST',
        'Taxation',
        'Financial Reporting',
        'Microsoft Excel',
        'Bookkeeping',
        'Accounts Payable',
        'Accounts Receivable',
    ],
    'Digital Marketing Executive': [
        'SEO',
        'SEM',
        'Google Analytics',
        'Social Media Marketing',
        'Content Marketing',
        'Email Marketing',
        'Google Ads',
        'Canva',
    ],
    'Customer Support Executive': [
        'Customer Service',
        'Communication Skills',
        'CRM',
        'Email Support',
        'Call Handling',
        'Problem Solving',
        'Ticketing',
        'Product Knowledge',
    ],
}

ROLE_MATCH_PROFILES = {
    'Python Full Stack Developer': {
        'skills': ROLE_SKILLS['Python Full Stack Developer'],
        'alternatives': ['Django Developer', 'Python Developer', 'Backend Developer', 'API Developer', 'Junior Software Engineer'],
    },
    'Backend Developer': {
        'skills': ROLE_SKILLS['Backend Developer'],
        'alternatives': ['Django Developer', 'Python Developer', 'API Developer', 'Junior Software Engineer', 'Database Application Developer'],
    },
    'Frontend Developer': {
        'skills': ROLE_SKILLS['Frontend Developer'],
        'alternatives': ['UI Developer', 'React Developer', 'JavaScript Developer', 'Web Developer', 'Frontend Engineer'],
    },
    'Data Analyst': {
        'skills': ROLE_SKILLS['Data Analyst'],
        'alternatives': ['Reporting Analyst', 'Business Analyst', 'MIS Analyst', 'Power BI Analyst', 'Data Reporting Executive'],
    },
    'Machine Learning Engineer': {
        'skills': ROLE_SKILLS['Machine Learning Engineer'],
        'alternatives': ['AI Engineer', 'Data Scientist', 'ML Developer'],
    },
    'AI Engineer': {
        'skills': ['Python', 'Machine Learning', 'Deep Learning', 'Natural Language Processing', 'TensorFlow', 'PyTorch', 'LangChain'],
        'alternatives': ['Machine Learning Engineer', 'NLP Engineer', 'Generative AI Developer'],
    },
    'Data Scientist': {
        'skills': ['Python', 'SQL', 'Machine Learning', 'Statistics', 'Pandas', 'NumPy', 'Data Visualization'],
        'alternatives': ['Machine Learning Engineer', 'Data Analyst', 'Analytics Consultant'],
    },
    'Business Intelligence Analyst': {
        'skills': ['SQL', 'Power BI', 'Tableau', 'Microsoft Excel', 'Data Visualization', 'Dashboard Development', 'Reporting'],
        'alternatives': ['Power BI Analyst', 'Reporting Analyst', 'Business Analyst'],
    },
    'AR Analyst': {
        'skills': ROLE_SKILLS['AR Analyst'],
        'alternatives': ['Medical Billing Specialist', 'Revenue Cycle Analyst', 'Denial Management Analyst'],
    },
    'HR Executive': {
        'skills': ROLE_SKILLS['HR Executive'],
        'alternatives': ['HR Coordinator', 'Recruitment Executive', 'Talent Acquisition Associate'],
    },
    'Accountant': {
        'skills': ['Accounting', 'Tally', 'GST', 'Taxation', 'Financial Reporting', 'Microsoft Excel', 'Bookkeeping'],
        'alternatives': ['Accounts Executive', 'Tax Assistant', 'Finance Associate'],
    },
    'Digital Marketing Executive': {
        'skills': ['SEO', 'SEM', 'Google Analytics', 'Social Media Marketing', 'Content Marketing', 'Email Marketing'],
        'alternatives': ['SEO Executive', 'Social Media Executive', 'Performance Marketing Associate'],
    },
    'Customer Support Executive': {
        'skills': ['Customer Service', 'Communication Skills', 'CRM', 'Email Support', 'Call Handling', 'Problem Solving'],
        'alternatives': ['Customer Success Associate', 'Support Specialist', 'Helpdesk Executive'],
    },
    'DevOps Engineer': {
        'skills': ['Docker', 'AWS', 'CI/CD', 'Git', 'Microservices', 'Unit Testing'],
        'alternatives': ['Cloud Engineer', 'Build and Release Engineer', 'Platform Engineer'],
    },
}

STOP_WORDS = {
    'a',
    'an',
    'and',
    'are',
    'as',
    'at',
    'be',
    'by',
    'for',
    'from',
    'in',
    'is',
    'it',
    'of',
    'on',
    'or',
    'our',
    'the',
    'to',
    'with',
    'you',
    'your',
    'we',
    'will',
    'work',
    'role',
    'job',
    'candidate',
    'has',
    'have',
    'must',
    'preferred',
    'experience',
    'knowledge',
    'skills',
    'skill',
    'should',
    'required',
    'responsibilities',
    'requirements',
}

JOB_TITLE_WORDS = {
    'senior',
    'junior',
    'analyst',
    'associate',
    'executive',
    'manager',
    'specialist',
}

JOB_DESCRIPTION_SKILLS = [
    'Medical Billing',
    'Revenue Cycle Management',
    'RCM',
    'AR Calling',
    'Insurance Eligibility Verification',
    'Denial Management',
    'HIPAA Compliance',
    'Microsoft Excel',
    'Communication Skills',
    'Problem Solving',
    'Time Management',
    'Accounts Receivable',
    'Claims Processing',
    'Payment Posting',
    'Patient Billing',
    'Insurance Follow Up',
    'Python',
    'Django',
    'Flask',
    'FastAPI',
    'HTML',
    'CSS',
    'JavaScript',
    'React',
    'TypeScript',
    'Redux',
    'Next.js',
    'Angular',
    'Bootstrap',
    'SQL',
    'MySQL',
    'PostgreSQL',
    'MongoDB',
    'Git',
    'GitHub',
    'REST APIs',
    'REST API',
    'API Integration',
    'Authentication',
    'Database Design',
    'Docker',
    'AWS',
    'CI/CD',
    'Unit Testing',
    'Microservices',
    'Java',
    'Spring Boot',
    'Hibernate',
    'Maven',
    'Node.js',
    'Express.js',
    'Machine Learning',
    'Deep Learning',
    'Natural Language Processing',
    'Pandas',
    'NumPy',
    'Scikit-learn',
    'Model Training',
    'Data Preprocessing',
    'TensorFlow',
    'PyTorch',
    'LangChain',
    'Vector Database',
    'Data Visualization',
    'Dashboard Development',
    'Statistics',
    'Jupyter',
    'Power BI',
    'Tableau',
    'Dashboard',
    'Reporting',
    'ETL',
    'Business Analysis',
    'Excel',
    'Recruitment',
    'Interviewing',
    'Employee Relations',
    'Onboarding',
    'Payroll',
    'Employee Engagement',
    'HR Policies',
    'Performance Management',
    'MS Office',
    'Data Entry',
    'Process Documentation',
    'Quality Check',
    'Customer Service',
    'Operations',
    'Lesson Planning',
    'Classroom Management',
    'Curriculum Development',
    'Assessment',
    'Student Engagement',
    'Student Assessment',
    'Subject Knowledge',
    'Online Teaching',
    'Accounting',
    'Tally',
    'GST',
    'Taxation',
    'Financial Reporting',
    'Bookkeeping',
    'Accounts Payable',
    'Accounts Receivable',
    'SEO',
    'SEM',
    'Google Analytics',
    'Social Media Marketing',
    'Content Marketing',
    'Email Marketing',
    'Google Ads',
    'Canva',
    'CRM',
    'Email Support',
    'Call Handling',
    'Ticketing',
    'Product Knowledge',
]

SKILL_ALIASES = {
    'Microsoft Excel': ['microsoft excel', 'ms excel', 'excel'],
    'MS Excel': ['ms excel', 'microsoft excel', 'excel'],
    'Excel': ['excel', 'microsoft excel', 'ms excel'],
    'Revenue Cycle Management': ['revenue cycle management'],
    'RCM': ['rcm'],
    'AR Calling': ['ar calling', 'accounts receivable calling'],
    'Insurance Eligibility Verification': [
        'insurance eligibility verification',
        'eligibility verification',
    ],
    'HIPAA Compliance': ['hipaa compliance', 'hipaa'],
    'REST APIs': ['rest api', 'rest apis', 'restful api', 'restful apis'],
    'REST API': ['rest api', 'rest apis', 'restful api', 'restful apis'],
    'Git': ['git', 'github', 'git hub'],
    'GitHub': ['github', 'git hub', 'git'],
    'CI/CD': ['ci/cd', 'ci cd', 'continuous integration', 'continuous deployment'],
    'Unit Testing': ['unit testing', 'unit tests', 'test cases'],
    'Microservices': ['microservices', 'microservice architecture'],
    'AWS': ['aws', 'amazon web services'],
    'Next.js': ['next.js', 'next js', 'nextjs'],
    'Node.js': ['node.js', 'node js', 'nodejs'],
    'Express.js': ['express.js', 'express js', 'expressjs'],
    'Scikit-learn': ['scikit-learn', 'scikit learn', 'sklearn'],
    'Power BI': ['power bi', 'powerbi'],
    'MS Office': ['ms office', 'microsoft office'],
}

CANONICAL_SKILL_NAMES = {
    'GitHub': 'Git',
    'REST API': 'REST APIs',
}

SKILL_GUIDANCE = {
    'Docker': {
        'why': 'Recruiters value Docker because it shows deployment and environment-management ability.',
        'how': 'Containerize a Django or API project and run it with a database service.',
        'certification': 'Docker Essentials.',
    },
    'AWS': {
        'why': 'AWS experience signals production deployment and cloud-readiness.',
        'how': 'Deploy a small web app using EC2, S3, IAM, and environment variables.',
        'certification': 'AWS Cloud Practitioner.',
    },
    'CI/CD': {
        'why': 'CI/CD shows that you can automate testing and delivery like a production team.',
        'how': 'Create a GitHub Actions pipeline that runs tests on every push.',
        'certification': 'GitHub Actions or DevOps fundamentals.',
    },
    'Microservices': {
        'why': 'Microservices are important for scalable backend architecture.',
        'how': 'Split one app into two REST services and document their API contract.',
        'certification': 'Cloud native microservices fundamentals.',
    },
    'React': {
        'why': 'React is a common requirement for modern frontend roles.',
        'how': 'Build reusable components and connect them to a live API.',
        'certification': 'Meta Front-End Developer.',
    },
    'TypeScript': {
        'why': 'TypeScript reduces frontend defects and is preferred in larger teams.',
        'how': 'Convert a JavaScript dashboard into typed components and API models.',
        'certification': 'TypeScript fundamentals.',
    },
    'Power BI': {
        'why': 'Power BI is a core tool for business reporting and dashboard roles.',
        'how': 'Build a dashboard with DAX measures, filters, and business KPIs.',
        'certification': 'Microsoft PL-300 Power BI Data Analyst.',
    },
    'Machine Learning': {
        'why': 'Machine learning is central to predictive analytics and AI roles.',
        'how': 'Train, evaluate, and explain a supervised model on a real dataset.',
        'certification': 'Machine Learning specialization.',
    },
    'REST APIs': {
        'why': 'REST APIs are essential for integrating frontend, backend, and third-party systems.',
        'how': 'Build authenticated CRUD APIs and document endpoints with examples.',
        'certification': 'API development fundamentals.',
    },
    'Git': {
        'why': 'Git is expected for collaboration, version control, and production workflows.',
        'how': 'Publish projects with clean commits, branches, README files, and issue tracking.',
        'certification': 'Git and GitHub fundamentals.',
    },
}

ROLE_NAME_SKILL_RULES = [
    (
        ['java'],
        ['Java', 'Spring Boot', 'Hibernate', 'REST APIs', 'MySQL', 'Maven', 'Git'],
    ),
    (
        ['hr', 'human resources'],
        ['Recruitment', 'Interviewing', 'Employee Relations', 'Payroll', 'Communication Skills', 'MS Excel'],
    ),
    (
        ['teacher', 'teaching', 'faculty', 'trainer'],
        ['Lesson Planning', 'Classroom Management', 'Subject Knowledge', 'Student Assessment', 'Communication Skills'],
    ),
    (
        ['frontend', 'front end', 'ui developer'],
        ROLE_SKILLS['Frontend Developer'],
    ),
    (
        ['backend', 'back end', 'api developer'],
        ROLE_SKILLS['Backend Developer'],
    ),
    (
        ['data analyst', 'reporting analyst'],
        ROLE_SKILLS['Data Analyst'],
    ),
    (
        ['machine learning', 'ml engineer'],
        ROLE_SKILLS['Machine Learning Engineer'],
    ),
    (
        ['ar analyst', 'accounts receivable'],
        ROLE_SKILLS['AR Analyst'],
    ),
]

SINGLE_WORD_SKILLS = {
    'Python',
    'Django',
    'Flask',
    'FastAPI',
    'HTML',
    'CSS',
    'JavaScript',
    'React',
    'TypeScript',
    'Redux',
    'Next.js',
    'Angular',
    'Bootstrap',
    'SQL',
    'MySQL',
    'PostgreSQL',
    'MongoDB',
    'Docker',
    'AWS',
    'CI/CD',
    'Microservices',
    'Git',
    'GitHub',
    'Java',
    'Hibernate',
    'Maven',
    'Pandas',
    'NumPy',
    'TensorFlow',
    'PyTorch',
    'LangChain',
    'Statistics',
    'Jupyter',
    'Tableau',
    'Dashboard',
    'Reporting',
    'ETL',
    'Excel',
    'Recruitment',
    'Interviewing',
    'Onboarding',
    'Payroll',
    'Operations',
    'Accounting',
    'Tally',
    'GST',
    'Taxation',
    'SEO',
    'SEM',
    'Canva',
    'CRM',
    'Ticketing',
    'RCM',
}


def home(request):
    return render(request, 'analyzer/home.html')


def upload(request):
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.cleaned_data['resume']
            storage = FileSystemStorage(location=settings.MEDIA_ROOT / 'resumes')
            saved_name = storage.save(resume.name, resume)
            saved_path = Path(storage.path(saved_name))
            selected_role = resolve_selected_role(
                form.cleaned_data.get('job_role', ''),
                form.cleaned_data.get('custom_role_name', ''),
                form.cleaned_data.get('job_description', ''),
            )

            request.session['resume_file_name'] = saved_name
            request.session['resume_text'] = extract_pdf_text(saved_path)
            request.session['selected_role'] = selected_role
            request.session['dropdown_role'] = form.cleaned_data.get('job_role', '')
            request.session['custom_role_name'] = form.cleaned_data.get('custom_role_name', '').strip()
            request.session['job_description'] = form.cleaned_data.get('job_description', '').strip()

            return redirect('result')
    else:
        form = ResumeUploadForm()

    return render(request, 'analyzer/upload.html', {'form': form})


def result(request):
    resume_text = request.session.get('resume_text', '')
    selected_role = request.session.get('selected_role', 'No role selected')
    job_description = request.session.get('job_description', '')
    ats_result = calculate_ats_result(resume_text, selected_role, job_description)
    resume_quality = analyze_resume_quality(resume_text, ats_result)
    resume_strength_items = identify_resume_strengths(resume_text, ats_result, resume_quality)
    weak_areas = identify_weak_areas(resume_text, ats_result, resume_quality)

    context = {
        'score': ats_result['score'],
        'matched_skills': ats_result['matched_skills'],
        'missing_skills': ats_result['missing_skills'],
        'missing_skill_guidance': build_missing_skill_guidance(ats_result['missing_skills'], selected_role),
        'required_skills': ats_result['required_skills'],
        'matched_skill_count': ats_result['matched_skill_count'],
        'total_required_skill_count': ats_result['total_required_skill_count'],
        'scoring_source': ats_result['scoring_source'],
        'ats_status': ats_result['ats_status'],
        'ats_explanation': ats_result['ats_explanation'],
        'primary_role_match': ats_result['primary_role_match'],
        'alternative_role_matches': ats_result['alternative_role_matches'],
        'resume_strengths': ats_result['resume_strengths'],
        'resume_strength_items': resume_strength_items,
        'improvement_areas': ats_result['improvement_areas'],
        'weak_areas': weak_areas,
        'resume_quality': resume_quality,
        'selected_role': selected_role,
        'recommended_role': ats_result['recommended_role'],
        'recommendations': ats_result['recommendations'],
        'resume_file_name': request.session.get('resume_file_name', ''),
        'resume_text': resume_text,
        'job_description': job_description,
    }
    return render(request, 'analyzer/result.html', context)


def about(request):
    return render(request, 'analyzer/about.html')


def resolve_selected_role(job_role, custom_role_name, job_description):
    custom_role_name = custom_role_name.strip()

    if custom_role_name:
        return custom_role_name

    if job_role:
        return job_role

    if job_description.strip():
        return 'Custom Role'

    return 'No role selected'


def extract_pdf_text(pdf_path):
    reader = PdfReader(str(pdf_path))
    pages = []

    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text.strip())

    return '\n\n'.join(pages) or 'No readable text could be extracted from this PDF.'


def calculate_ats_result(resume_text, selected_role, job_description=''):
    if job_description:
        required_skills = extract_job_description_keywords(job_description)
        scoring_source = 'Job description keywords'
    elif selected_role in ROLE_SKILLS:
        required_skills = ROLE_SKILLS[selected_role]
        scoring_source = 'Predefined role list'
    else:
        required_skills = generate_required_skills_from_role(selected_role)
        scoring_source = 'Generated from role name'
    required_skills = normalize_skill_list(required_skills)

    normalized_text = normalize_text(resume_text)
    matched_skills = [
        skill
        for skill in required_skills
        if any(
            contains_skill_phrase(normalized_text, alias)
            for alias in SKILL_ALIASES.get(skill, [skill])
        )
    ]
    missing_skills = [
        skill
        for skill in required_skills
        if skill not in matched_skills
    ]
    score = round((len(matched_skills) / len(required_skills)) * 100) if required_skills else 0
    role_matches = calculate_role_matches(matched_skills, selected_role)

    return {
        'score': score,
        'matched_skills': matched_skills,
        'missing_skills': missing_skills,
        'required_skills': required_skills,
        'matched_skill_count': len(matched_skills),
        'total_required_skill_count': len(required_skills),
        'scoring_source': scoring_source,
        'ats_status': get_ats_status(score),
        'ats_explanation': get_ats_explanation(score, scoring_source),
        'primary_role_match': role_matches['primary_role_match'],
        'alternative_role_matches': role_matches['alternative_role_matches'],
        'resume_strengths': matched_skills[:6],
        'improvement_areas': missing_skills[:8],
        'recommended_role': role_matches['primary_role_match'],
        'recommendations': build_recommendations(missing_skills, selected_role, score),
    }


def extract_job_description_keywords(job_description):
    normalized_description = normalize_text(job_description)
    curated_skills = sorted(
        {skill for skills in ROLE_SKILLS.values() for skill in skills}
        | set(JOB_DESCRIPTION_SKILLS),
        key=len,
        reverse=True,
    )
    keywords = []

    for skill in curated_skills:
        if is_generic_single_word_skill(skill):
            continue

        aliases = SKILL_ALIASES.get(skill, [skill])
        if any(contains_skill_phrase(normalized_description, alias) for alias in aliases):
            display_skill = clean_skill_name(skill)
            if display_skill == 'Excel' and 'Microsoft Excel' in keywords:
                continue

            keywords.append(display_skill)

    return normalize_skill_list(keywords)


def normalize_skill_list(skills):
    normalized = []

    for skill in skills:
        canonical_skill = canonicalize_skill(skill)
        if canonical_skill and canonical_skill not in normalized:
            normalized.append(canonical_skill)

    return normalized


def canonicalize_skill(skill):
    cleaned_skill = clean_skill_name(skill)
    return CANONICAL_SKILL_NAMES.get(cleaned_skill, cleaned_skill)


def analyze_resume_quality(resume_text, ats_result):
    normalized_text = normalize_text(resume_text)
    checks = [
        build_quality_check(
            'Contact Information',
            has_contact_information(resume_text),
            'Recruiters need a professional email plus phone, LinkedIn, Git, or portfolio link to contact you quickly.',
        ),
        build_quality_check(
            'Professional Summary',
            contains_any_phrase(normalized_text, ['summary', 'profile', 'objective', 'professional summary']),
            'A short role-focused summary helps recruiters understand your fit in the first scan.',
        ),
        build_quality_check(
            'Skills Section',
            contains_any_phrase(normalized_text, ['skills', 'technical skills', 'core competencies']),
            'A clear skills section improves ATS parsing and recruiter scanning.',
        ),
        build_quality_check(
            'Experience Section',
            contains_any_phrase(normalized_text, ['experience', 'work experience', 'professional experience', 'employment']),
            'Experience proves practical exposure beyond listed keywords.',
        ),
        build_quality_check(
            'Education',
            contains_any_phrase(normalized_text, ['education', 'degree', 'university', 'college', 'bachelor', 'master']),
            'Education details help recruiters validate background and eligibility.',
        ),
        build_quality_check(
            'Projects',
            contains_any_phrase(normalized_text, ['projects', 'project', 'portfolio']),
            'Projects show applied ability and are especially important for students and career switchers.',
        ),
        build_quality_check(
            'Certifications',
            contains_any_phrase(normalized_text, ['certification', 'certifications', 'certified', 'course']),
            'Certifications strengthen credibility for missing or newer skills.',
        ),
        build_quality_check(
            'Formatting',
            has_readable_formatting(resume_text),
            'ATS-friendly formatting needs clear headings, readable spacing, and bullet-style content.',
        ),
        build_quality_check(
            'Achievement Statements',
            has_action_or_impact_language(normalized_text),
            'Achievement bullets show what you delivered, not just what you handled.',
        ),
        build_quality_check(
            'Quantifiable Results',
            has_quantifiable_results(resume_text),
            'Numbers, percentages, timelines, and scale make achievements more convincing.',
        ),
    ]
    coverage_weight = min(ats_result['score'], 100)
    structure_score = round((sum(1 for check in checks if check['passed']) / len(checks)) * 100)
    quality_score = round((structure_score * 0.7) + (coverage_weight * 0.3))
    missing_reasons = [check['why'] for check in checks if not check['passed']]

    return {
        'score': quality_score,
        'rating': get_resume_quality_rating(quality_score),
        'why': build_resume_quality_explanation(quality_score, missing_reasons),
        'checks': checks,
    }


def build_quality_check(name, passed, why):
    return {'name': name, 'passed': passed, 'why': why}


def has_contact_information(resume_text):
    has_email = re.search(r'[\w.+-]+@[\w-]+\.[\w.-]+', resume_text) is not None
    has_phone = re.search(r'(\+?\d[\d\s().-]{7,}\d)', resume_text) is not None
    has_profile_link = re.search(r'(linkedin|github|portfolio|https?://)', resume_text, re.IGNORECASE) is not None
    return has_email and (has_phone or has_profile_link)


def contains_any_phrase(normalized_text, phrases):
    return any(contains_skill_phrase(normalized_text, phrase) for phrase in phrases)


def has_readable_formatting(resume_text):
    lines = [line.strip() for line in resume_text.splitlines() if line.strip()]
    bullet_count = sum(1 for line in lines if line.startswith(('-', '*')))
    heading_count = sum(1 for line in lines if line.isupper() or line.endswith(':'))
    return len(lines) >= 8 and (bullet_count >= 3 or heading_count >= 3)


def has_action_or_impact_language(normalized_text):
    action_terms = [
        'built',
        'created',
        'developed',
        'implemented',
        'improved',
        'reduced',
        'increased',
        'managed',
        'delivered',
        'designed',
        'optimized',
    ]
    return any(contains_skill_phrase(normalized_text, term) for term in action_terms)


def has_quantifiable_results(resume_text):
    return re.search(r'(\d+%|\d+\+? users|\d+\+? projects|\d+\+? clients|\d+\+? reports|\d+\s*(months|days|hours|years))', resume_text, re.IGNORECASE) is not None


def get_resume_quality_rating(score):
    if score >= 90:
        return 'Excellent'
    if score >= 80:
        return 'Strong'
    if score >= 70:
        return 'Good'
    if score >= 50:
        return 'Average'
    return 'Needs Improvement'


def build_resume_quality_explanation(score, missing_reasons):
    if not missing_reasons:
        return 'Your resume has strong structure, clear sections, and enough evidence for recruiters to evaluate quickly.'

    top_reasons = ' '.join(missing_reasons[:3])
    return f'The quality rating is {get_resume_quality_rating(score)} because these areas need attention: {top_reasons}'


def identify_resume_strengths(resume_text, ats_result, resume_quality):
    strengths = []

    if ats_result['matched_skill_count'] >= max(1, round(ats_result['total_required_skill_count'] * 0.6)):
        strengths.append('Good alignment with target role keywords.')
    if ats_result['matched_skills']:
        strengths.append(f"Strong skill signals: {', '.join(ats_result['matched_skills'][:5])}.")
    if any(check['name'] == 'Projects' and check['passed'] for check in resume_quality['checks']):
        strengths.append('Relevant project experience is visible.')
    if any(check['name'] == 'Experience Section' and check['passed'] for check in resume_quality['checks']):
        strengths.append('Clear work experience section is present.')
    if any(check['name'] == 'Certifications' and check['passed'] for check in resume_quality['checks']):
        strengths.append('Certifications or courses strengthen credibility.')

    return strengths or ['The resume can be analyzed, but it needs stronger role-specific evidence.']


def identify_weak_areas(resume_text, ats_result, resume_quality):
    weak_areas = []

    for check in resume_quality['checks']:
        if not check['passed']:
            weak_areas.append({'title': check['name'], 'why': check['why']})

    if ats_result['missing_skills']:
        weak_areas.append(
            {
                'title': 'Missing role-specific keywords',
                'why': f"Important skills are absent: {', '.join(ats_result['missing_skills'][:6])}.",
            }
        )

    return weak_areas or [{'title': 'No major weak area detected', 'why': 'The resume covers the key structural and keyword areas for this scan.'}]


def build_missing_skill_guidance(missing_skills, selected_role):
    guidance = []

    for skill in missing_skills:
        detail = SKILL_GUIDANCE.get(
            skill,
            {
                'why': f'Recruiters use {skill} as evidence of fit for {selected_role}.',
                'how': f'Practice {skill} through a small role-relevant project and mention it in your skills and project sections.',
                'certification': f'Complete a focused beginner course or certification for {skill}.',
            },
        )
        guidance.append(
            {
                'skill': skill,
                'why': detail['why'],
                'how': detail['how'],
                'certification': detail['certification'],
            }
        )

    return guidance


def generate_required_skills_from_role(role_name):
    normalized_role = normalize_text(role_name)

    for keywords, skills in ROLE_NAME_SKILL_RULES:
        if any(contains_skill_phrase(normalized_role, keyword) for keyword in keywords):
            return list(dict.fromkeys(skills))

    role_tokens = [
        token
        for token in normalized_role.split()
        if token not in STOP_WORDS and token not in JOB_TITLE_WORDS
    ]
    generated_skills = []

    for token in role_tokens:
        for skill in JOB_DESCRIPTION_SKILLS:
            if contains_skill_phrase(normalize_text(skill), token):
                generated_skills.append(skill)

    if generated_skills:
        return list(dict.fromkeys(generated_skills))

    return ['Communication Skills', 'Problem Solving', 'Time Management']


def normalize_text(value):
    value = value.lower()
    value = re.sub(r'[^a-z0-9+#.]+', ' ', value)
    return re.sub(r'\s+', ' ', value).strip()


def contains_skill_phrase(normalized_text, phrase):
    normalized_phrase = normalize_text(phrase)
    if not normalized_phrase or normalized_phrase in STOP_WORDS:
        return False

    pattern = r'(?<![a-z0-9])' + re.escape(normalized_phrase) + r'(?![a-z0-9])'
    return re.search(pattern, normalized_text) is not None


def clean_skill_name(skill):
    return re.sub(r'\s+', ' ', skill.strip(' .,;:()[]{}')).strip()


def is_generic_single_word_skill(skill):
    normalized_skill = skill.lower()
    return (
        normalized_skill in STOP_WORDS
        or normalized_skill in JOB_TITLE_WORDS
        or (' ' not in skill and skill not in SINGLE_WORD_SKILLS)
    )


def recommend_role(selected_role, score):
    if score >= 75:
        return selected_role

    if score >= 45:
        return f'Junior {selected_role}'

    return 'Resume needs more role-specific keywords'


def get_ats_status(score):
    if score >= 90:
        return 'Excellent Match'
    if score >= 80:
        return 'Strong Match'
    if score >= 70:
        return 'Good Match'
    if score >= 60:
        return 'Moderate Match'
    if score >= 50:
        return 'Needs Improvement'
    return 'Poor Match'


def get_ats_explanation(score, scoring_source):
    if score >= 90:
        return (
            f'This is an excellent ATS match based on {scoring_source}. '
            'The resume covers nearly all required skills and should be competitive for recruiter screening.'
        )

    if score >= 80:
        return (
            f'This is a strong ATS match based on {scoring_source}. '
            'The resume has solid role alignment, with a few gaps to close.'
        )

    if score >= 70:
        return (
            f'This is a good ATS match based on {scoring_source}. '
            'The profile is relevant, but missing skills may reduce shortlisting chances.'
        )

    if score >= 60:
        return (
            f'This is a moderate ATS match based on {scoring_source}. '
            'The resume needs stronger role-specific evidence and keyword coverage.'
        )

    if score >= 50:
        return (
            f'This resume needs improvement based on {scoring_source}. '
            'Several required skills are missing or not clearly supported by projects and experience.'
        )

    return (
        f'This is a poor ATS match based on {scoring_source}. '
        'The resume should be restructured around the target role with stronger skills, projects, and measurable experience.'
    )


def calculate_role_matches(matched_skills, selected_role):
    matched = set(matched_skills)
    scored_roles = []

    for role, profile in ROLE_MATCH_PROFILES.items():
        profile_skills = set(normalize_skill_list(profile['skills']))
        overlap = len(matched & profile_skills)
        score = overlap / len(profile_skills) if profile_skills else 0
        selected_role_tie_breaker = 1 if role == selected_role else 0
        scored_roles.append((score, overlap, selected_role_tie_breaker, role, profile['alternatives']))

    scored_roles.sort(reverse=True)
    best_score, best_overlap, selected_role_tie_breaker, best_role, best_alternatives = scored_roles[0]

    if best_overlap == 0:
        selected_profile = ROLE_MATCH_PROFILES.get(selected_role)
        return {
            'primary_role_match': selected_role,
            'alternative_role_matches': selected_profile['alternatives'][:5] if selected_profile else [],
        }

    alternatives = [
        role
        for score, overlap, selected_role_tie_breaker, role, options in scored_roles[1:]
        if overlap > 0 and role != best_role
    ][:2]
    alternatives.extend(best_alternatives)

    clean_alternatives = []
    for role in alternatives:
        if role != best_role and role not in clean_alternatives:
            clean_alternatives.append(role)

    return {
        'primary_role_match': best_role,
        'alternative_role_matches': clean_alternatives[:5],
    }


def build_recommendations(missing_skills, selected_role, score):
    if score >= 90:
        return [
            {
                'title': 'Highlight strengths',
                'skill': selected_role,
                'suggestion': 'Keep the strongest matched skills in the top summary and first project or experience bullets.',
            },
            {
                'title': 'Add proof links',
                'skill': selected_role,
                'suggestion': 'Add LinkedIn, Git, portfolio, dashboards, case studies, or live project links so recruiters can verify your work.',
            },
            {
                'title': 'Add leadership and impact',
                'skill': selected_role,
                'suggestion': 'Add measurable achievements, ownership examples, mentoring, process improvement, or leadership signals.',
            },
        ]

    recommendations = []

    if score >= 70:
        recommendations.append(
            {
                'title': 'Close targeted skill gaps',
                'skill': selected_role,
                'suggestion': 'Add the missing skills naturally in skills, projects, and work bullets where you have real exposure.',
            }
        )
        recommendations.append(
            {
                'title': 'Improve project depth',
                'skill': selected_role,
                'suggestion': 'For each major project, mention the problem, tools used, your contribution, and measurable outcome.',
            }
        )
    elif score >= 50:
        recommendations.extend(
            [
                {
                    'title': 'Build practical exposure',
                    'skill': selected_role,
                    'suggestion': f'Create two or three {selected_role} projects that use the most important missing skills.',
                },
                {
                    'title': 'Improve experience descriptions',
                    'skill': selected_role,
                    'suggestion': 'Rewrite vague responsibilities into accomplishment bullets with action verbs, tools, metrics, and outcomes.',
                },
                {
                    'title': 'Add certifications',
                    'skill': selected_role,
                    'suggestion': 'Add one role-relevant certification or course for the highest-priority missing skill.',
                },
            ]
        )
    else:
        recommendations.extend(
            [
                {
                    'title': 'Major resume improvements needed',
                    'skill': selected_role,
                    'suggestion': f'Restructure the resume around {selected_role}, add a targeted summary, and place core skills near the top.',
                },
                {
                    'title': 'Follow a learning roadmap',
                    'skill': selected_role,
                    'suggestion': 'Learn the missing skills in priority order, then build beginner projects that demonstrate each skill.',
                },
                {
                    'title': 'Add beginner proof',
                    'skill': selected_role,
                    'suggestion': 'Publish simple projects, README files, screenshots, and short explanations to show practical progress.',
                },
            ]
        )

    for skill in missing_skills[:8]:
        recommendations.append(
            {
                'title': f'Build evidence for {skill}',
                'skill': skill,
                'suggestion': (
                    f'Add {skill} only if you can support it with a project, certification, practice example, or work bullet.'
                ),
            }
        )

    return recommendations
