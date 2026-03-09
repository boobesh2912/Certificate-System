# Certificate System Backend

FastAPI backend for generating professional training certificates with QR verification.

## What Is Implemented
- PDF certificate generation with clean professional layout
- Two template types:
  - `technical`
  - `behavioral`
- Course-based appreciation message (changes by template)
- QR code generation linking to verification page
- Verification API and browser validation page
- PostgreSQL database support

## Core Deliverables
- Working certificate PDF
- QR-based verification
- Certificate database table
- Verification API and validation page

## Project Structure
- `main.py` API routes and authorization checks
- `certificate_generator.py` PDF rendering, template selection, QR generation
- `database.py` SQLAlchemy engine/session setup
- `models.py` DB models
- `schemas.py` request schemas
- `requirements.txt` Python dependencies
- `.env.example` environment template

## Prerequisites
- Python 3.11+
- PostgreSQL running on your machine
- Database created: `certificate_system`
- psycopg2 (installed via `pip install -r requirements.txt`)

## Database Setup
```powershell
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE certificate_system;

# Exit
\q
```

Tables are auto-created on first application run.

## Environment Setup
1. Copy env template:
   - PowerShell: `Copy-Item .env.example .env`
2. Edit `.env` values:
   - `DATABASE_URL=postgresql+psycopg://postgres:<password>@localhost:5432/certificate_system`
   - `VERIFY_BASE_URL=http://127.0.0.1:8000`

## Installation
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run
```powershell
uvicorn main:app --reload
```

## API Endpoints

### Generate Certificate
- **POST** `/certificates/generate` - Create and generate a new certificate
  - Returns: `cert_id`, `course_type`, `download_url`, `verify_url`, `api_verify_url`

### Download Certificate
- **GET** `/certificates/{cert_id}/download` - Download PDF certificate file

### Verify Certificate
- **GET** `/api/verify/{cert_id}` - API verification (returns JSON)
  - Use for: programmatic verification, backend systems
  - Returns: JSON with certificate data and validity status

- **GET** `/verify/{cert_id}` - Page verification (returns HTML)
  - Use for: browser display, manual verification
  - Renders: styled HTML table with certificate information

### Swagger UI
Access API documentation at: `http://127.0.0.1:8000/docs`

## Generate Certificate Request
```json
{
  "student_name": "Boobesh AG",
  "course_name": "Python Fundamentals",
  "batch": "Batch-A",
  "issued_date": "2026-03-09",
  "course_type": "technical"
}
```

`course_type` options:
- `technical`
- `behavioral`

If `course_type` is not sent, the system auto-detects from course name keywords.

## Example cURL
```bash
curl -X POST "http://127.0.0.1:8000/certificates/generate" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d "{\"student_name\":\"Boobesh AG\",\"course_name\":\"Python Fundamentals\",\"batch\":\"Batch-A\",\"issued_date\":\"2026-03-09\",\"course_type\":\"technical\"}"
```

## Response Examples

### POST /certificates/generate (Success)
```json
{
  "cert_id": "a8ce9e3b-d299-424c-a83a-87efa034a4bd",
  "course_type": "technical",
  "download_url": "/certificates/a8ce9e3b-d299-424c-a83a-87efa034a4bd/download",
  "verify_url": "/verify/a8ce9e3b-d299-424c-a83a-87efa034a4bd",
  "api_verify_url": "/api/verify/a8ce9e3b-d299-424c-a83a-87efa034a4bd"
}
```

### GET /api/verify/{cert_id} (Valid)
```json
{
  "valid": true,
  "cert_id": "a8ce9e3b-d299-424c-a83a-87efa034a4bd",
  "student_name": "Boobesh AG",
  "course_name": "Python Fundamentals",
  "course_type": "technical",
  "batch": "Batch-A",
  "issued_date": "2026-03-09"
}
```

### GET /api/verify/{cert_id} (Invalid)
```json
{
  "valid": false,
  "message": "Certificate not found"
}
```

## GitHub Push Checklist
1. Ensure `.env` is not committed (`.gitignore` already excludes it)
2. Commit source files and `README.md`
3. Keep secrets only in local `.env`

## Certificate Features
- **PDF Generation**: Professional certificate with student details and course information
- **QR Code**: Embedded QR code links directly to the verification page
- **Dynamic Templates**: Separate layouts for "technical" and "behavioral" courses with custom appreciation messages
- **Database Storage**: All certificates stored in PostgreSQL for verification
- **Verification**: Two-way verification (API for systems, HTML page for users)

## Troubleshooting

### Port 8000 Already in Use
```powershell
# Use different port
uvicorn main:app --reload --port 8001
```

### Database Connection Error
- Verify PostgreSQL is running
- Check `DATABASE_URL` in `.env` has correct password
- Ensure database `certificate_system` exists

### Certificate PDF Not Found
- Check `/certificates` directory exists
- Verify certificate was generated successfully from response
- Check file permissions on the certificates folder
