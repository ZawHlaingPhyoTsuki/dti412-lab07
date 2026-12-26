
# DTI412 Lab 07
## Smart Internship Management System

### Technologies
- Python
- Django
- Django REST Framework
- Postman

### Features
- Student Profile API
- Internship Request API
- ModelSerializer
- Nested Serializer
- GPA Validation
- Internship Date Validation
- ModelViewSet
- DefaultRouter
- Approve and Reject Actions
- CRUD Operations

### API Endpoints
- /api/v1/students/
- /api/v1/requests/
- /api/v1/requests/{id}/approve/
- /api/v1/requests/{id}/reject/

### Run Project

Install dependencies:

```bash
pip install -r requirements.txt
```

Run migrations:

```bash
python manage.py migrate
```

Start server:

```bash
python manage.py runserver
```
