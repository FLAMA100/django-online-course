from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.views import generic
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Course, Enrollment, Submission, Question, Choice


def registration_request(request):
    context = {}
    if request.method == 'GET':
        return render(request, 'onlinecourse/user_registration_bootstrap.html', context)
    elif request.method == 'POST':
        username = request.POST['username']
        password = request.POST['psw']
        first_name = request.POST['firstname']
        last_name = request.POST['lastname']
        from django.contrib.auth.models import User
        user_exist = False
        try:
            User.objects.get(username=username)
            user_exist = True
        except User.DoesNotExist:
            logger = __import__('logging').getLogger(__name__)
            logger.error("New user")
        if not user_exist:
            user = User.objects.create_user(
                username=username,
                first_name=first_name,
                last_name=last_name,
                password=password,
            )
            login(request, user)
            return redirect("onlinecourse:index")
        else:
            context['message'] = "User already exists."
            return render(request, 'onlinecourse/user_registration_bootstrap.html', context)


def login_request(request):
    context = {}
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['psw']
        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('onlinecourse:index')
        else:
            context['message'] = "Invalid username or password."
            return render(request, 'onlinecourse/user_login_bootstrap.html', context)
    else:
        return render(request, 'onlinecourse/user_login_bootstrap.html', context)


def logout_request(request):
    logout(request)
    return redirect('onlinecourse:index')


def check_if_enrolled(user, course):
    is_enrolled = False
    if user.id is not None:
        num_results = Enrollment.objects.filter(user=user, course=course).count()
        if num_results > 0:
            is_enrolled = True
    return is_enrolled


class CourseListView(generic.ListView):
    template_name = 'onlinecourse/course_list_bootstrap.html'
    context_object_name = 'course_list'

    def get_queryset(self):
        user = self.request.user
        courses = Course.objects.order_by('-total_enrollment')[:10]
        for course in courses:
            if user.is_authenticated:
                course.is_enrolled = check_if_enrolled(user, course)
        return courses


class CourseDetailView(generic.DetailView):
    model = Course
    template_name = 'onlinecourse/course_details_bootstrap.html'

    def get_object(self, queryset=None):
        course = super().get_object(queryset)
        user = self.request.user
        if user.is_authenticated:
            course.is_enrolled = check_if_enrolled(user, course)
        return course


def enroll(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    user = request.user

    is_enrolled = check_if_enrolled(user, course)
    if not is_enrolled and user.is_authenticated:
        Enrollment.objects.create(user=user, course=course, mode='honor')
        course.total_enrollment += 1
        course.save()

    return HttpResponseRedirect(
        reverse(viewname='onlinecourse:course_details', args=[course_id])
    )


@login_required
def submit(request, course_id):
    """
    Handle exam submission:
    1. Get the user's enrollment for the course.
    2. Create a new Submission linked to that enrollment.
    3. Collect selected choice IDs from POST data.
    4. Add chosen choices to the submission.
    5. Redirect to show_exam_result.
    """
    course = get_object_or_404(Course, pk=course_id)
    user = request.user

    # Get user's enrollment
    enrollment = get_object_or_404(Enrollment, user=user, course=course)

    # Create a submission for this enrollment
    submission = Submission.objects.create(enrollment=enrollment)

    # Get all selected choice IDs from POST
    submitted_answers = request.POST.getlist('choice')

    # Add each selected choice to the submission
    for choice_id in submitted_answers:
        choice = get_object_or_404(Choice, pk=int(choice_id))
        submission.choices.add(choice)
    submission.save()

    return HttpResponseRedirect(
        reverse('onlinecourse:show_exam_result', args=[course_id, submission.id])
    )


@login_required
def show_exam_result(request, course_id, submission_id):
    """
    Calculate and display exam results:
    1. Get the course and submission.
    2. Retrieve all questions for the course.
    3. For each question, check if the user's selected choices are all correct.
    4. Calculate total score.
    5. Determine pass/fail (>= 80% to pass).
    6. Render the exam result template.
    """
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)

    # Get selected choice IDs
    selected_ids = submission.choices.values_list('id', flat=True)

    # Get all questions for this course (via lessons)
    questions = Question.objects.filter(course=course)

    # Calculate total score
    total_score = 0
    for question in questions:
        if question.is_get_score(selected_ids):
            total_score += question.grade
            question.is_correct = True
        else:
            question.is_correct = False

    # Calculate max possible score
    max_score = sum(q.grade for q in questions)
    course.total_score = max_score

    # Pass threshold: 80%
    passed = (total_score >= 0.8 * max_score) if max_score > 0 else False

    context = {
        'course': course,
        'submission': submission,
        'questions': questions,
        'total_score': total_score,
        'passed': passed,
    }
    return render(request, 'onlinecourse/exam_result.html', context)
