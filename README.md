# Django Online Course App — IBM Final Project

A Django-based Online Course application with exam/assessment features.

## Features
- Course listing and detail views
- User registration, login, logout
- Course enrollment/unenrollment
- Exam submission with multiple-choice questions
- Automatic grading and result display (pass threshold: 80%)
- Django Admin with inline editing for Questions and Choices

## Project Structure
```
djangocourse/
├── manage.py
├── requirements.txt
├── .gitignore
├── mysite/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── onlinecourse/
    ├── models.py       # Course, Lesson, Question, Choice, Submission, Enrollment
    ├── admin.py        # QuestionInline, ChoiceInline, QuestionAdmin, LessonAdmin
    ├── views.py        # submit(), show_exam_result() + existing views
    ├── urls.py         # All URL patterns including submit & show_exam_result
    ├── apps.py
    └── templates/
        └── onlinecourse/
            ├── course_list_bootstrap.html
            ├── course_details_bootstrap.html
            ├── exam_result.html
            ├── user_login_bootstrap.html
            └── user_registration_bootstrap.html
```

## Setup & Run

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd djangocourse

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run migrations
python manage.py makemigrations
python manage.py migrate

# 5. Create superuser (for admin access)
python manage.py createsuperuser

# 6. Run the server
python manage.py runserver
```

Then open:
- App: http://127.0.0.1:8000/onlinecourse/
- Admin: http://127.0.0.1:8000/admin/

## Key Models
| Model | Description |
|-------|-------------|
| `Course` | Main course entity |
| `Lesson` | Lessons belonging to a course |
| `Question` | Exam questions linked to a course |
| `Choice` | Answer choices for each question |
| `Submission` | A learner's exam submission (holds selected choices) |
| `Enrollment` | Links a user to a course |
