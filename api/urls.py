from django.urls import path

from .views import (
    ApplicationListView,
    ApplicationStatusUpdateView,
    CandidateRegisterView,
    CandidateResumeUploadView,
    EmployerRegisterView,
    JobApplyView,
    JobDetailView,
    JobListCreateView,
)

urlpatterns = [
    path('employers/register/', EmployerRegisterView.as_view(), name='employer-register'),
    path('candidates/register/', CandidateRegisterView.as_view(), name='candidate-register'),
    path('candidates/<int:id>/resume/', CandidateResumeUploadView.as_view(), name='candidate-resume-upload'),
    path('jobs/', JobListCreateView.as_view(), name='job-list-create'),
    path('jobs/<int:id>/', JobDetailView.as_view(), name='job-detail'),
    path('jobs/<int:id>/apply/', JobApplyView.as_view(), name='job-apply'),
    path('applications/', ApplicationListView.as_view(), name='application-list'),
    path(
        'applications/<int:id>/status/',
        ApplicationStatusUpdateView.as_view(),
        name='application-status-update',
    ),
]
