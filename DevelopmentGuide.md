# Development Specification
## Multilingual Internal System Support & Request Assistance Chatbot

**Project Type:** Proof of Concept (PoC)  
**Version:** 1.1  
**Frontend:** Nuxt 3  
**Backend:** FastAPI  
**Machine Learning:** Scikit-learn  
**Database:** PostgreSQL  
**Architecture:** Traditional ML-based Intent Classification

---

# 1. Project Overview

## 1.1 Project Objective

Develop a multilingual internal system support chatbot that helps employees interact with and understand their organization's internal workflow system.

The chatbot should support English, Khmer and mixed English-Khmer messages.

The chatbot should provide the following capabilities:

1. Explain how to use the internal system.
2. Guide employees through creating and submitting requests.
3. Explain how to view, edit and cancel requests.
4. Explain request and form statuses.
5. Guide employees on how to change request status where permitted.
6. Help employees request IT support.
7. Troubleshoot common system errors.
8. Retrieve predefined support answers using a knowledge base.

The system must use traditional Machine Learning for intent classification.

**Technology restriction:** Do not use LLMs, generative AI APIs or external AI services.

## 1.2 Main Chatbot Capabilities

### A. System Usage Assistance

Help employees understand how to use the internal system.

Examples:
- How do I create a request?
- Where can I find my submitted forms?
- How do I edit a request?
- How can I check my request status?
- How do I find the approval history?

### B. Request Management Assistance

Help employees understand how to manage existing requests.

Examples:
- How do I cancel a request?
- Can I change my request status?
- How do I resubmit a rejected request?
- Can I edit a request that is already submitted?
- How do I withdraw a pending request?

### C. IT Support Assistance

Help employees report technical issues and request assistance.

Examples:
- I cannot log in.
- The system keeps showing an error.
- I cannot submit my form.
- I want to request technical support.
- How do I report a system problem?
- My request has been stuck in pending status.

### D. Workflow Assistance

Explain request approval workflows and status transitions.

Examples:
- What does Pending Approval mean?
- Who needs to approve my request?
- Why was my request rejected?
- What happens after submission?
- How do I check who is currently reviewing my request?

---

# 2. Project Scope

## 2.1 Included Features

- Multilingual chatbot interface.
- English and Khmer support.
- Mixed-language question support.
- Traditional ML intent classification.
- Knowledge base answer retrieval.
- Request management guidance.
- IT support request guidance.
- Basic support ticket submission for the demo.
- Request status explanation.
- Confidence threshold and fallback responses.
- Conversation history.
- User feedback.
- Basic model evaluation.

## 2.2 Excluded Features

Do not implement the following in the initial version:

- LLM integration.
- Generative AI.
- Voice recognition.
- Image classification.
- Direct integration with the company's production workflow system.
- Real request approval or authorization.
- Automatic modification of production form statuses.
- Real employee authentication integration.
- Complex administrator dashboard.
- Kubernetes or cloud deployment.
- Automatic ML retraining.

The demo may simulate support ticket creation and request management, but it must not modify actual company records.

---

# 3. Supported Chatbot Intents

Implement the following initial intents.

## 3.1 System Usage

| Intent Code | Description |
|---|---|
| CREATE_REQUEST | Explain how to create a new request |
| VIEW_REQUEST | Explain where to view submitted requests |
| EDIT_REQUEST | Explain how to edit an existing request |
| GENERAL_HELP | Explain general system functionality |

## 3.2 Request Management

| Intent Code | Description |
|---|---|
| CANCEL_REQUEST | Explain how to cancel or withdraw a request |
| CHECK_STATUS | Explain how to check request status |
| CHANGE_STATUS | Explain how to change a request or form status where permitted |
| RESUBMIT_REQUEST | Explain how to resubmit a rejected request |
| APPROVAL_PROCESS | Explain request approval processes |
| VIEW_APPROVAL_HISTORY | Explain how to view approval history |

## 3.3 IT Support

| Intent Code | Description |
|---|---|
| REQUEST_SUPPORT | Help employees submit an IT support request |
| REPORT_SYSTEM_ERROR | Report a system error or unexpected behavior |
| LOGIN_ISSUE | Troubleshoot login problems |
| PASSWORD_RESET | Explain password reset procedures |
| SUBMISSION_ERROR | Troubleshoot form submission problems |
| PENDING_REQUEST_ISSUE | Explain requests that appear stuck or delayed |

These intents form the initial classification scope. Additional intents can be introduced later.

---

# 4. Example User Questions

The model must recognize different wordings of the same intent.

## 4.1 Create Request

Intent: `CREATE_REQUEST`

English:
- How do I create a request?
- I want to submit a new request.
- Where can I create a new form?
- Show me how to make a request.

Khmer:
- តើខ្ញុំបង្កើតសំណើថ្មីដោយរបៀបណា?
- ខ្ញុំចង់បង្កើតសំណើថ្មី។
- តើត្រូវចូលទៅណាដើម្បីដាក់សំណើ?
- សូមប្រាប់ពីរបៀបបង្កើតសំណើ។

## 4.2 Cancel Request

Intent: `CANCEL_REQUEST`

English:
- How do I cancel my request?
- I want to withdraw my submission.
- Can I delete a submitted request?
- How can I stop a request that I submitted?

Khmer:
- តើខ្ញុំអាចលុបសំណើដែលបានដាក់ហើយបានទេ?
- ខ្ញុំចង់បោះបង់សំណើរបស់ខ្ញុំ។
- តើធ្វើដូចម្តេចដើម្បីបោះបង់សំណើ?
- ខ្ញុំចង់ដកសំណើដែលបានដាក់។

## 4.3 Change Form Status

Intent: `CHANGE_STATUS`

English:
- How do I change my form status?
- Can I change a request from Draft to Submitted?
- How can I update the status of my request?
- Why can't I change the status?

Khmer:
- តើខ្ញុំអាចប្តូរស្ថានភាពសំណើបានដោយរបៀបណា?
- ខ្ញុំចង់ផ្លាស់ប្តូរ Status របស់ Form។
- តើធ្វើដូចម្តេចដើម្បីប្តូរ Status?
- ហេតុអ្វីខ្ញុំមិនអាចប្តូរ Status បាន?

Important: The chatbot must explain that available status transitions depend on the system's workflow rules and user permissions. It must not assume that employees can manually change every status.

## 4.4 Request IT Support

Intent: `REQUEST_SUPPORT`

English:
- How do I request technical support?
- I need help from IT.
- Where can I report a system problem?
- I want to create a support ticket.
- Can someone from IT help me?

Khmer:
- ខ្ញុំចង់ស្នើសុំជំនួយពីផ្នែក IT។
- តើខ្ញុំអាចស្នើសុំជំនួយបច្ចេកទេសបានដោយរបៀបណា?
- ខ្ញុំមានបញ្ហាក្នុងការប្រើប្រាស់ប្រព័ន្ធ។
- តើខ្ញុំអាចរាយការណ៍បញ្ហាប្រព័ន្ធនៅឯណា?

## 4.5 Report System Error

Intent: `REPORT_SYSTEM_ERROR`

English:
- The system is showing an error.
- I received an unexpected error.
- Something is wrong with the system.
- The application is not working.

Khmer:
- ប្រព័ន្ធបង្ហាញ Error។
- ខ្ញុំជួបបញ្ហាពេលប្រើប្រាស់ប្រព័ន្ធ។
- ប្រព័ន្ធមិនដំណើរការទេ។

---

# 5. Important Chatbot Workflows

The chatbot should support several guided conversations rather than only returning static FAQ answers.

## 5.1 Workflow: Request IT Support

Example conversation:

**Employee:**
I want to request IT support.

**Chatbot:**
Sure. I can help you submit a support request.

What type of issue are you experiencing?

- Login problem
- System error
- Form submission problem
- Access permission
- Other

**Employee:**
I cannot submit my form.

**Chatbot:**
Please provide a short description of the problem.

**Employee:**
The Submit button does not work.

**Chatbot:**
Please provide the affected module or form name.

**Employee:**
KPI Request Form.

**Chatbot:**
Here is your support request summary:

- Issue Type: Form Submission Problem
- Module: KPI Request Form
- Description: Submit button does not work.

Would you like to submit this support request?

**Employee:**
Yes.

**Chatbot:**
Your support request has been recorded successfully.

Support Reference: SUP-000001

Status: Open

### Required behavior

For the demo:

1. Recognize `REQUEST_SUPPORT`.
2. Ask for the issue category.
3. Collect a short problem description.
4. Collect the affected module or form.
5. Show a summary.
6. Ask for confirmation.
7. Save the support ticket in PostgreSQL.
8. Return a generated support reference number.

The chatbot must not claim a ticket was submitted before the database confirms successful creation.

## 5.2 Workflow: Cancel Request

Example conversation:

**Employee:**
How can I cancel my request?

**Chatbot:**
You can usually cancel or withdraw a request if its current workflow status allows it.

Please provide your request reference number.

**Employee:**
REQ-000123.

**Chatbot:**
For this demo, request REQ-000123 is currently Pending Approval.

You can refer to the cancellation instructions for this status.

Would you like to view the cancellation steps?

### Required behavior

1. Recognize `CANCEL_REQUEST`.
2. Explain the cancellation procedure.
3. Optionally collect a request reference.
4. Explain that cancellation availability depends on the request status.
5. Do not directly cancel an actual company request in the initial demo.

If request data is unavailable, return general guidance rather than inventing its status.

## 5.3 Workflow: Change Form Status

Example conversation:

**Employee:**
How do I change my form status?

**Chatbot:**
Which status are you trying to change?

- Draft to Submitted
- Submitted to Withdrawn
- Rejected to Resubmitted
- Other

**Employee:**
Draft to Submitted.

**Chatbot:**
To submit a draft form:

1. Open My Requests.
2. Find your draft request.
3. Open the request details.
4. Complete all mandatory fields.
5. Select Submit.

The system will update the status if the submission passes validation and workflow rules.

### Required behavior

1. Recognize `CHANGE_STATUS`.
2. Ask for the current and target status if necessary.
3. Retrieve relevant instructions from the knowledge base.
4. Explain applicable workflow restrictions.
5. Never promise a status change unless an authorized backend operation actually completes it.

## 5.4 Workflow: Check Request Status

Example conversation:

**Employee:**
Where can I check my request status?

**Chatbot:**
You can check it by following these steps:

1. Open My Requests.
2. Search for your request.
3. Open the request details.
4. Check the current status and approval history.

For the first demo, provide instructions only. Do not retrieve real company request information.

---

# 6. Knowledge Base Design

The chatbot should retrieve predefined answers from PostgreSQL.

Knowledge records must support multiple languages and optional categories.

Example:

```json
{
  "intent_code": "CANCEL_REQUEST",
  "language": "en",
  "answer": "Open My Requests, select the relevant request and follow the cancellation procedure if the current status allows it.",
  "category": "Request Management"
}
```

For support requests, store guidance describing the required information and submission procedure.

For status changes, store guidance describing:
- Current status.
- Allowed target status.
- Required actions.
- Workflow restrictions.

Do not hardcode all answers inside Python source files.

---

# 7. Database Design

Create the following PostgreSQL tables.

## 7.1 support_intents

Stores supported classification intents.

```text
id              SERIAL PRIMARY KEY
intent_code     VARCHAR(100) UNIQUE
description     TEXT
created_at      TIMESTAMP
```

## 7.2 training_examples

Stores labeled training messages.

```text
id              SERIAL PRIMARY KEY
message         TEXT
intent_id       INTEGER REFERENCES support_intents(id)
language        VARCHAR(20)
created_at      TIMESTAMP
```

## 7.3 support_knowledge

Stores multilingual support answers.

```text
id              SERIAL PRIMARY KEY
intent_id       INTEGER REFERENCES support_intents(id)
language        VARCHAR(20)
answer          TEXT
created_at      TIMESTAMP
updated_at      TIMESTAMP
```

Add a unique constraint on `(intent_id, language)`.

## 7.4 chat_messages

Stores chatbot conversations.

```text
id                  SERIAL PRIMARY KEY
session_id          VARCHAR(100)
message             TEXT
predicted_intent    VARCHAR(100)
confidence          FLOAT
response            TEXT
status              VARCHAR(30)
created_at          TIMESTAMP
```

## 7.5 user_feedback

Stores feedback.

```text
id              SERIAL PRIMARY KEY
message_id      INTEGER REFERENCES chat_messages(id)
is_helpful      BOOLEAN
comment         TEXT
created_at      TIMESTAMP
```

## 7.6 support_tickets

Stores support requests created through the chatbot demo.

```text
id                  SERIAL PRIMARY KEY
ticket_reference    VARCHAR(50) UNIQUE
session_id          VARCHAR(100)
issue_category      VARCHAR(100)
module_name         VARCHAR(150)
description         TEXT
status              VARCHAR(30)
created_at          TIMESTAMP
```

Use an initial ticket status of `OPEN`.

The demo does not need a complete IT ticketing system. Basic ticket creation and reference generation are sufficient.

---

# 8. Machine Learning Design

Use supervised text classification.

Initial pipeline:

```text
User Message
     |
     v
Text Normalization
     |
     v
TF-IDF Character N-grams
     |
     v
Logistic Regression
     |
     v
Predicted Intent
```

Requirements:

- Use Scikit-learn.
- Use TF-IDF.
- Use Logistic Regression.
- Test character-level and word-level approaches where appropriate.
- Support English, Khmer and mixed-language messages.
- Use a held-out test dataset.
- Evaluate precision, recall, F1-score and confusion matrix.
- Display prediction confidence as a model score.
- Implement a configurable confidence threshold.

Start with approximately 30–50 varied examples per intent across the supported languages.

Do not automatically retrain the model from user feedback.

---

# 9. Backend Architecture

Use FastAPI with separated responsibilities.

Suggested services:

```text
services/
├── chatbot_service.py
├── classification_service.py
├── knowledge_service.py
└── support_ticket_service.py
```

Responsibilities:

**chatbot_service.py**
- Coordinate chatbot conversation.
- Call intent classification.
- Retrieve knowledge.
- Handle fallback responses.

**classification_service.py**
- Load trained model.
- Normalize incoming text.
- Predict intent.
- Return confidence score.

**knowledge_service.py**
- Retrieve support answers.
- Select answer language.
- Handle unavailable answers.

**support_ticket_service.py**
- Create support ticket records.
- Generate support reference numbers.
- Retrieve demo ticket information.

---

# 10. Backend API Specification

Implement these REST endpoints.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/chat` | Send chatbot message |
| GET | `/api/chat/history/{session_id}` | Retrieve conversation |
| POST | `/api/feedback` | Submit chatbot feedback |
| GET | `/api/knowledge` | List knowledge base records |
| POST | `/api/support-tickets` | Create a support ticket after confirmation |
| GET | `/api/support-tickets/{reference}` | Retrieve demo support ticket details |

The main `/api/chat` endpoint should coordinate the chatbot flow.

Example request:

```json
{
  "session_id": "demo-session-001",
  "message": "I cannot submit my KPI request",
  "language": "en"
}
```

Example response:

```json
{
  "session_id": "demo-session-001",
  "intent": "SUBMISSION_ERROR",
  "confidence": 0.91,
  "language": "en",
  "answer": "Please check all mandatory fields and validation errors before submitting.",
  "status": "answered"
}
```

For multi-step support ticket creation, maintain a conversation state for the current session.

The chatbot should distinguish between:
- A user asking how to request support.
- A user actually beginning a support ticket.
- A user confirming submission.

Only create the ticket after explicit confirmation.

---

# 11. Frontend Requirements

Build a responsive Nuxt 3 chatbot interface.

The interface must contain:

1. Chat message area.
2. User and assistant message bubbles.
3. Message input.
4. Send button.
5. Language selector.
6. Suggested questions.
7. Loading indicator.
8. Helpful / Not Helpful buttons.
9. Clear conversation button.

Add suggested actions such as:

- Create a request
- Check request status
- Cancel a request
- Change form status
- Request IT support
- Report a system error

For guided workflows, display selectable options and confirmation prompts.

The interface should support English and Khmer text rendering.

For demo purposes, provide an expandable classification detail section showing:
- Predicted intent.
- Confidence.
- Response language.

Do not hardcode support answers in the frontend.

---

# 12. Conversation Management

Implement simple session-based conversation state.

For the demo, the application should remember:

- Current session ID.
- Conversation history.
- Current workflow, if collecting support ticket information.
- Previously collected ticket details.
- Whether the user has confirmed submission.

Example:

```text
User: I want IT support.
Bot: What type of issue?

User: System error.
Bot: Which module?

User: KPI form.
Bot: Describe the issue.

User: Submit button is not working.
Bot: Here is your support request summary.
     Would you like to submit?

User: Yes.
Bot: Support ticket created successfully.
```

Conversation state can initially be managed using PostgreSQL records and simple backend logic.

Do not require an advanced conversational AI framework.

---

# 13. Security and Business Rules

Even though this is a demo, enforce the following:

1. Do not expose database credentials.
2. Validate user input.
3. Do not reveal other users' conversation information.
4. Do not claim support tickets were created without successful database insertion.
5. Do not claim requests were cancelled or statuses changed unless an authorized operation actually succeeded.
6. Explain that status transitions depend on workflow rules.
7. Never invent request IDs, approval statuses or support ticket results.
8. Keep demo data separate from production company data.

The initial demo should only create its own support ticket records. It must not directly modify the real internal workflow system.

---

# 14. Development Phases

## Phase 1 — Project Setup

- Create Nuxt application.
- Create FastAPI application.
- Configure PostgreSQL.
- Configure environment variables.
- Test frontend-to-backend communication.

**Deliverable:** Running application skeleton.

## Phase 2 — Dataset and ML

- Define initial intents.
- Prepare multilingual training data.
- Implement text preprocessing.
- Train TF-IDF + Logistic Regression.
- Evaluate English, Khmer and mixed-language performance.
- Save trained model.

**Deliverable:** Working intent classifier.

## Phase 3 — Knowledge Base

- Create database tables.
- Insert intent definitions.
- Insert multilingual answers.
- Implement knowledge retrieval.

**Deliverable:** Working support answer retrieval.

## Phase 4 — Chatbot Backend

- Implement chatbot service.
- Implement classification service.
- Implement confidence threshold.
- Implement conversation history.
- Implement session state.

**Deliverable:** Working chatbot API.

## Phase 5 — Support Workflows

- Implement guided IT support request flow.
- Implement support ticket creation.
- Implement ticket reference generation.
- Implement cancel request guidance.
- Implement change status guidance.
- Implement request status guidance.

**Deliverable:** Functional support assistance workflows.

## Phase 6 — Frontend

- Build chatbot UI.
- Connect Nuxt to FastAPI.
- Add language selection.
- Add suggested actions.
- Add guided conversation options.
- Add feedback buttons.

**Deliverable:** Functional chatbot interface.

## Phase 7 — Docker and Testing

- Create backend Dockerfile.
- Configure Docker Compose.
- Configure PostgreSQL volume and healthcheck.
- Verify model loading.
- Test all chatbot workflows.
- Document setup and execution.

**Deliverable:** Complete local demo.

---

# 15. Acceptance Criteria

The demo is complete when:

- [ ] Users can ask questions in English.
- [ ] Users can ask questions in Khmer.
- [ ] Users can ask mixed-language questions.
- [ ] Different wordings map to the same intent.
- [ ] The chatbot explains how to create requests.
- [ ] The chatbot explains how to view requests.
- [ ] The chatbot explains how to edit requests.
- [ ] The chatbot explains how to cancel requests.
- [ ] The chatbot explains how to change form statuses where permitted.
- [ ] The chatbot explains approval workflows.
- [ ] Users can request IT support through a guided conversation.
- [ ] Support tickets are saved after user confirmation.
- [ ] The chatbot can provide ticket reference numbers.
- [ ] The chatbot handles unknown questions.
- [ ] Low-confidence predictions trigger clarification.
- [ ] Conversation history is stored.
- [ ] Feedback is stored.
- [ ] Docker Compose starts the application successfully.

---

# 16. Coding Agent Instructions

The coding agent must:

1. Follow the specified architecture.
2. Use Nuxt 3, FastAPI, PostgreSQL and Scikit-learn.
3. Use traditional ML only.
4. Keep training separate from inference.
5. Keep knowledge base answers separate from the ML model.
6. Implement guided conversation flows using ordinary backend logic.
7. Keep request-management features instructional in the initial demo.
8. Implement support ticket creation only in the demo database.
9. Require explicit confirmation before creating support tickets.
10. Never simulate successful operations that were not actually executed.
11. Avoid unnecessary libraries and frameworks.
12. Implement one phase at a time.
13. Test each phase before proceeding.
14. Preserve existing working functionality.
15. Provide setup instructions and a summary of implemented functionality.

Do not implement direct modification of production requests, approval decisions or form statuses.

---

# 17. Final Expected Deliverable

The final product should be a small multilingual internal system support assistant.

Employees should be able to:

- Ask questions about using the system.
- Get guidance on creating and managing requests.
- Understand form and approval statuses.
- Learn how to cancel or resubmit requests.
- Request technical support.
- Report system problems.
- Submit a demo support ticket.
- Receive relevant answers in English or Khmer.

The chatbot must demonstrate that traditional Machine Learning can identify user intent and that predefined knowledge and backend conversation logic can provide useful support.

**Development priority:** Build a reliable intent classifier and knowledge retrieval system first. Add guided support workflows second. Prioritize a functional end-to-end demo over unnecessary enterprise features.