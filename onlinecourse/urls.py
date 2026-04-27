from django.urls import path
from . import views

app_name = 'onlinecourse'

urlpatterns = [
    # Home/index — list all courses
    path(route='', view=views.CourseListView.as_view(), name='index'),

    # Course enrollment
    path(route='enroll/<int:course_id>/', view=views.enroll, name='enroll'),

    # Course detail page
    path(route='course/<int:pk>/', view=views.CourseDetailView.as_view(), name='course_details'),

    # Exam submission — Task 5 & 6
    path(route='course/<int:course_id>/submit/', view=views.submit, name='submit'),

    # Show exam result — Task 5 & 6
    path(
        route='course/<int:course_id>/submission/<int:submission_id>/result/',
        view=views.show_exam_result,
        name='show_exam_result'
    ),

    # Auth
    path(route='registration/', view=views.registration_request, name='registration'),
    path(route='login/', view=views.login_request, name='login'),
    path(route='logout/', view=views.logout_request, name='logout'),
]
