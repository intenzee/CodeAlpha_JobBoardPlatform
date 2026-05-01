from rest_framework import serializers

from .models import Candidate, Employer, JobApplication, JobListing, Resume


class EmployerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employer
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class JobListingSerializer(serializers.ModelSerializer):
    employer = EmployerSerializer(read_only=True)

    class Meta:
        model = JobListing
        fields = [
            'id',
            'title',
            'description',
            'salary_min',
            'salary_max',
            'location',
            'job_type',
            'status',
            'created_at',
            'employer',
        ]
        read_only_fields = ['id', 'created_at', 'employer']


class JobListingCreateSerializer(serializers.ModelSerializer):
    employer = serializers.PrimaryKeyRelatedField(queryset=Employer.objects.all())

    class Meta:
        model = JobListing
        fields = [
            'id',
            'title',
            'description',
            'salary_min',
            'salary_max',
            'location',
            'job_type',
            'status',
            'created_at',
            'employer',
        ]
        read_only_fields = ['id', 'created_at']

    def validate(self, attrs):
        salary_min = attrs.get('salary_min')
        salary_max = attrs.get('salary_max')
        if salary_min is not None and salary_max is not None and salary_min > salary_max:
            raise serializers.ValidationError('salary_min cannot be greater than salary_max.')
        return attrs


class CandidateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Candidate
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class ResumeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = ['id', 'candidate', 'file', 'uploaded_at']
        read_only_fields = ['id', 'candidate', 'uploaded_at']


class JobApplicationCandidateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Candidate
        fields = ['id', 'name']


class JobApplicationJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobListing
        fields = ['id', 'title']


class JobApplicationSerializer(serializers.ModelSerializer):
    candidate = JobApplicationCandidateSerializer(read_only=True)
    job = JobApplicationJobSerializer(read_only=True)
    candidate_id = serializers.PrimaryKeyRelatedField(
        source='candidate',
        queryset=Candidate.objects.all(),
        write_only=True,
    )
    job_id = serializers.PrimaryKeyRelatedField(
        source='job',
        queryset=JobListing.objects.all(),
        write_only=True,
        required=False,
    )

    class Meta:
        model = JobApplication
        fields = [
            'id',
            'candidate',
            'candidate_id',
            'job',
            'job_id',
            'status',
            'cover_letter',
            'applied_at',
        ]
        read_only_fields = ['id', 'applied_at', 'candidate', 'job']
