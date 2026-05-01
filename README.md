# Job Board Platform Backend (Django + DRF)

Backend API for a simple job board built with Django, Django REST Framework, and SQLite.

## Tech Stack

- Django
- Django REST Framework
- SQLite
- django-cors-headers (dev CORS support)

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run migrations:
   ```bash
   python manage.py migrate
   ```
3. Start server:
   ```bash
   python manage.py runserver
   ```

Base URL: `http://127.0.0.1:8000`

## Endpoints

### 1. Register Employer

- **POST** `/api/employers/register/`

```bash
curl -X POST http://127.0.0.1:8000/api/employers/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Acme Corp",
    "email": "hr@acme.com",
    "website": "https://acme.com",
    "description": "We build great products."
  }'
```

### 2. Register Candidate

- **POST** `/api/candidates/register/`

```bash
curl -X POST http://127.0.0.1:8000/api/candidates/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Doe",
    "email": "jane@example.com",
    "skills": "Python, Django, REST",
    "experience_years": 4
  }'
```

### 3. Upload Resume

- **POST** `/api/candidates/<id>/resume/` (multipart/form-data)

```bash
curl -X POST http://127.0.0.1:8000/api/candidates/1/resume/ \
  -F "file=@/absolute/path/to/resume.pdf"
```

### 4. List Open Jobs (with filters)

- **GET** `/api/jobs/`
- Query params: `q`, `location`, `job_type`

```bash
curl "http://127.0.0.1:8000/api/jobs/?q=django&location=bangalore&job_type=full-time"
```

### 5. Post a New Job

- **POST** `/api/jobs/` (requires `employer`)

```bash
curl -X POST http://127.0.0.1:8000/api/jobs/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Backend Developer",
    "description": "Build APIs using Django and DRF",
    "salary_min": "80000.00",
    "salary_max": "120000.00",
    "location": "Remote",
    "job_type": "remote",
    "status": "open",
    "employer": 1
  }'
```

### 6. Job Detail

- **GET** `/api/jobs/<id>/`

```bash
curl http://127.0.0.1:8000/api/jobs/1/
```

### 7. Apply to Job

- **POST** `/api/jobs/<id>/apply/` (requires `candidate_id`)

```bash
curl -X POST http://127.0.0.1:8000/api/jobs/1/apply/ \
  -H "Content-Type: application/json" \
  -d '{
    "candidate_id": 1,
    "cover_letter": "I am excited to apply for this role."
  }'
```

### 8. List Applications (with filters)

- **GET** `/api/applications/`
- Query params: `job_id`, `candidate_id`

```bash
curl "http://127.0.0.1:8000/api/applications/?job_id=1&candidate_id=1"
```

### 9. Update Application Status

- **PATCH** `/api/applications/<id>/status/`
- Body: `{"status": "shortlisted"}`

```bash
curl -X PATCH http://127.0.0.1:8000/api/applications/1/status/ \
  -H "Content-Type: application/json" \
  -d '{"status": "shortlisted"}'
```

## Allowed Choices

- `job_type`: `full-time`, `part-time`, `remote`, `contract`
- `job status`: `open`, `closed`
- `application status`: `applied`, `reviewed`, `shortlisted`, `rejected`, `hired`

## Notes

- Duplicate applications for the same `(candidate, job)` are prevented.
- Resume files are uploaded to `media/resumes/`.
- CORS is enabled for all origins in development.
