from django.contrib import admin

from .models import Candidate, Employer, JobApplication, JobListing, Resume


@admin.register(Employer)
class EmployerAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'website', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'email', 'website')


@admin.register(JobListing)
class JobListingAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'employer',
        'job_type',
        'status',
        'location',
        'salary_min',
        'salary_max',
        'created_at',
    )
    list_filter = ('status', 'job_type', 'location', 'created_at')
    search_fields = ('title', 'description', 'location', 'employer__name')


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'experience_years', 'created_at')
    list_filter = ('experience_years', 'created_at')
    search_fields = ('name', 'email', 'skills')


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'file', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('candidate__name', 'candidate__email')


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'job', 'status', 'applied_at')
    list_filter = ('status', 'applied_at')
    search_fields = ('candidate__name', 'candidate__email', 'job__title')
