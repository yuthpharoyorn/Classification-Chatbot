# Internal Support Chatbot MVP

Nuxt 3 frontend and FastAPI backend for English, Khmer, and mixed-language internal workflow support. Intent classification uses a scikit-learn character n-gram TF-IDF + Logistic Regression pipeline. Answers and training examples are seeded into PostgreSQL from `backend/app/data/seed.json`; startup trains and saves the classifier after seeding, and it is not trained from user feedback. A held-out split reports precision, recall, F1, and a confusion matrix in the backend startup log.

## Run locally with Docker Compose

1. Install Docker Desktop with Compose.
2. Copy `.env.example` to `.env` and change the local database password if needed.
3. From the repository root run `docker compose up --build`.
4. Open the chat UI at http://localhost:3000. The API docs are at http://localhost:8000/docs.

The first backend startup creates tables and seeds English and Khmer answers and classifier examples. Data persists in the `postgres_data` volume. To stop the services, use `docker compose down`; deleting the volume is only needed when you want to reset demo data.

## API

- `POST /api/chat` — `{ "session_id": "...", "message": "...", "language": "en" }`
- `GET /api/chat/history/{session_id}`
- `POST /api/feedback` — `{ "message_id": 1, "is_helpful": true, "comment": "..." }`
- `GET /api/knowledge`
- `POST /api/support-tickets` — ticket details plus `"confirmed": true`
- `GET /api/support-tickets/{reference}?session_id=...` (the ticket's creating session is required)
- `GET /api/support-requests/limits`
- `GET /api/support-requests/bulk-template.csv`
- `POST /api/support-requests/bulk-preview` — validate a CSV/XLSX user-and-change list before submission
- `POST /api/support-requests` — multipart `payload` JSON plus optional `attachments`; requires explicit `confirmed: true`
- `GET /api/health`

The guided ticket conversation stores a ticket only after the user explicitly replies Yes to the review summary. The standalone ticket endpoint also requires `confirmed: true`. It creates records only in this demo database. Request lookup, cancellation, approvals, and status changes are instructional and are not connected to company systems.

### Support request flow

Requests to change a workflow or user data can open a guided support request form. Ambiguous questions first let the user choose between instructions and submitting a request. The form supports workflow request IDs, affected users, multiple changes, CSV/XLSX bulk previews, attachments, a review step, and explicit confirmation. Requests and their change/user/attachment metadata are saved to PostgreSQL with an `SR-` reference. Uploaded files use randomized names in the private `support_uploads` Docker volume; files are not publicly served. The chatbot does not make the requested change in company systems.

Bulk files require `User ID`, `Field to change`, `Current value`, and `Requested new value` columns. A reason can be supplied when a requested value is not applicable. Preview reports row errors and conflicts before submission; invalid rows are not imported. Limits are configurable with `SUPPORT_MAX_USERS`, `SUPPORT_MAX_ATTACHMENTS`, `SUPPORT_MAX_ATTACHMENT_MB`, `SUPPORT_MAX_TOTAL_ATTACHMENT_MB`, `SUPPORT_MAX_BULK_MB`, and `SUPPORT_MAX_BULK_ROWS`.

Email notification is optional and uses SMTP. Configure `SUPPORT_TEAM_EMAIL`, `SMTP_HOST`, and `MAIL_FROM`; set `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, and `SMTP_USE_TLS` as needed by your SMTP provider. Without working SMTP settings, the request remains saved and its response reports that notification failed; it does not claim that email was sent. The default storage and email setup is for the MVP and should be reviewed before production use.

## Configuration

Compose reads `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` from the environment or `.env`. The backend uses `DATABASE_URL`. Do not use real company credentials or production data for this demo.
