from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Candidate, JobApplication, JobListing
from .serializers import (
    CandidateSerializer,
    EmployerSerializer,
    JobApplicationSerializer,
    JobListingCreateSerializer,
    JobListingSerializer,
    ResumeSerializer,
)


class EmployerRegisterView(APIView):
    def post(self, request):
        serializer = EmployerSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CandidateRegisterView(APIView):
    def post(self, request):
        serializer = CandidateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CandidateResumeUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, id):
        candidate = get_object_or_404(Candidate, pk=id)
        serializer = ResumeSerializer(data=request.data)
        if serializer.is_valid():
            resume = serializer.save(candidate=candidate)
            return Response(ResumeSerializer(resume).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class JobListCreateView(APIView):
    def get(self, request):
        queryset = JobListing.objects.filter(status='open').select_related('employer').order_by('-created_at')

        query = request.query_params.get('q')
        location = request.query_params.get('location')
        job_type = request.query_params.get('job_type')

        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(location__icontains=query)
                | Q(job_type__icontains=query)
            )
        if location:
            queryset = queryset.filter(location__icontains=location)
        if job_type:
            queryset = queryset.filter(job_type__iexact=job_type)

        serializer = JobListingSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = JobListingCreateSerializer(data=request.data)
        if serializer.is_valid():
            job = serializer.save()
            return Response(JobListingSerializer(job).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class JobDetailView(APIView):
    def get(self, request, id):
        job = get_object_or_404(JobListing.objects.select_related('employer'), pk=id)
        serializer = JobListingSerializer(job)
        return Response(serializer.data)


class JobApplyView(APIView):
    def post(self, request, id):
        job = get_object_or_404(JobListing, pk=id)
        if job.status != 'open':
            return Response(
                {'detail': 'Cannot apply to a closed job.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        candidate_id = request.data.get('candidate_id')
        if candidate_id is None:
            return Response(
                {'candidate_id': ['This field is required.']},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            candidate_id = int(candidate_id)
        except (TypeError, ValueError):
            return Response(
                {'candidate_id': ['A valid integer is required.']},
                status=status.HTTP_400_BAD_REQUEST,
            )

        candidate = get_object_or_404(Candidate, pk=candidate_id)
        duplicate_exists = JobApplication.objects.filter(candidate=candidate, job=job).exists()
        if duplicate_exists:
            return Response(
                {'detail': 'Candidate has already applied to this job.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        application = JobApplication.objects.create(
            candidate=candidate,
            job=job,
            cover_letter=request.data.get('cover_letter', ''),
        )
        return Response(JobApplicationSerializer(application).data, status=status.HTTP_201_CREATED)


class ApplicationListView(APIView):
    def get(self, request):
        queryset = JobApplication.objects.select_related('candidate', 'job').order_by('-applied_at')
        job_id = request.query_params.get('job_id')
        candidate_id = request.query_params.get('candidate_id')

        if job_id:
            queryset = queryset.filter(job_id=job_id)
        if candidate_id:
            queryset = queryset.filter(candidate_id=candidate_id)

        serializer = JobApplicationSerializer(queryset, many=True)
        return Response(serializer.data)


class ApplicationStatusUpdateView(APIView):
    VALID_TRANSITIONS = {
        'applied': {'reviewed', 'rejected'},
        'reviewed': {'shortlisted', 'rejected'},
        'shortlisted': {'hired', 'rejected'},
        'rejected': set(),
        'hired': set(),
    }

    def patch(self, request, id):
        application = get_object_or_404(JobApplication, pk=id)
        new_status = request.data.get('status')
        valid_statuses = {choice[0] for choice in JobApplication.STATUS_CHOICES}

        if new_status not in valid_statuses:
            return Response(
                {'detail': 'Invalid status value.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if new_status != application.status:
            allowed = self.VALID_TRANSITIONS.get(application.status, set())
            if new_status not in allowed:
                return Response(
                    {
                        'detail': (
                            f'Invalid transition from "{application.status}" '
                            f'to "{new_status}".'
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            application.status = new_status
            application.save(update_fields=['status'])

        return Response(JobApplicationSerializer(application).data)
