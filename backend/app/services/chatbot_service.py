import json
import re
from sqlalchemy.orm import Session
from app.database import ChatMessage, ChatSession
from app.services.classification_service import classify, detect_language, CONFIDENCE_THRESHOLD
from app.services.knowledge_service import get_answer
from app.services.support_ticket_service import create_ticket

def _session(db: Session, session_id: str) -> ChatSession:
    obj = db.get(ChatSession, session_id)
    if obj is None:
        obj = ChatSession(session_id=session_id, workflow=None, workflow_data="{}")
        db.add(obj); db.flush()
    return obj

def _confirmation(text: str):
    value = text.casefold().strip()
    if re.fullmatch(r"(yes|y|confirm|submit|សូមបញ្ជាក់|បាទ|ចាស)[.! ]*", value): return True
    if re.fullmatch(r"(no|n|cancel|stop|ទេ|បោះបង់)[.! ]*", value): return False
    return None

def _support_choice(text: str):
    value = text.casefold().strip()
    if re.search(r"\b(instruction|show me how|do it myself|steps)\b", value): return "instructions"
    if re.search(r"\b(no|cancel|stop|no thanks)\b", value): return "cancel"
    if re.search(r"\b(submit|support request|support team|open the form|start the form|yes|please do)\b", value): return "support"
    return None

def _explicit_change_request(text: str) -> bool:
    return bool(re.search(r"\b(i want to (change|update|modify|correct)|please (change|update|modify|correct)|i need support to (change|update|modify|correct)|ask support to (change|update|modify|correct))\b", text.casefold()))

def respond(db: Session, session_id: str, message: str, requested_language: str | None = None):
    state = _session(db, session_id)
    language = detect_language(message, requested_language)
    workflow, data = state.workflow, json.loads(state.workflow_data or "{}")
    intent, confidence = classify(db, message)
    status = "answered"
    ticket_details = None

    if workflow == "change_request":
        choice = _support_choice(message) if data.get("step") == "choose" else None
        if choice == "support":
            state.workflow, state.workflow_data = None, "{}"
            reply = "I’ll open the structured support request form. The support team will review it; no production data will be changed automatically." if language == "en" else "ខ្ញុំនឹងបើកទម្រង់សំណើជំនួយ។ ក្រុមជំនួយនឹងពិនិត្យសំណើ ហើយប្រព័ន្ធមិនកែប្រែទិន្នន័យពិតដោយស្វ័យប្រវត្តិទេ។"
            status = "support_form"
        elif choice == "instructions":
            state.workflow, state.workflow_data = None, "{}"
            original_intent = data.get("intent", intent)
            intent = original_intent
            confidence = float(data.get("confidence", confidence))
            reply = get_answer(db, original_intent, language) or ("Tell me what you want to change and I’ll suggest the available steps." if language == "en" else "សូមប្រាប់អ្វីដែលអ្នកចង់កែប្រែ ដើម្បីឱ្យខ្ញុំណែនាំជំហានដែលមាន។")
        elif choice == "cancel":
            state.workflow, state.workflow_data = None, "{}"
            reply = "Okay, I cancelled that choice. No request was created." if language == "en" else "យល់ព្រម ខ្ញុំបានបោះបង់ជម្រើសនេះ។ មិនមានសំណើណាមួយត្រូវបានបង្កើតទេ។"
            status = "cancelled"
        else:
            reply = "Would you like instructions to make the change yourself, or submit a support request for the team to handle?" if language == "en" else "តើអ្នកចង់បានការណែនាំដើម្បីកែប្រែដោយខ្លួនឯង ឬចង់ដាក់សំណើឱ្យក្រុមជំនួយដោះស្រាយ?"
            status = "awaiting_support_choice"
    elif workflow == "support":
        if data.get("step") == "confirm":
            answer = _confirmation(message)
            if answer is True:
                ticket = create_ticket(db, session_id, data["category"], data["module"], data["description"])
                reply = (f"Your support request was recorded. Reference: {ticket.ticket_reference}. Status: OPEN." if language == "en" else f"សំណើជំនួយត្រូវបានរក្សាទុក។ លេខយោង៖ {ticket.ticket_reference}។ ស្ថានភាព៖ OPEN។")
                ticket_details = {"reference": ticket.ticket_reference, "status": ticket.status,
                    "issue_category": ticket.issue_category, "module_name": ticket.module_name,
                    "description": ticket.description, "created_at": ticket.created_at}
                state.workflow, state.workflow_data = None, "{}"
                intent, confidence, status = "REQUEST_SUPPORT", 1.0, "ticket_created"
            elif answer is False:
                reply = "Okay, I did not submit the support request." if language == "en" else "យល់ព្រម ខ្ញុំមិនបានដាក់សំណើជំនួយទេ។"
                state.workflow, state.workflow_data = None, "{}"
                status = "cancelled"
            else:
                reply = "Please reply Yes to submit or No to cancel." if language == "en" else "សូមឆ្លើយ Yes ដើម្បីដាក់ស្នើ ឬ No ដើម្បីបោះបង់។"
                status = "awaiting_confirmation"
        elif data.get("step") == "category":
            data.update(category=message[:100], step="description")
            reply = "Please describe the problem briefly." if language == "en" else "សូមពិពណ៌នាបញ្ហាខ្លីៗ។"
            state.workflow_data, status = json.dumps(data), "collecting_ticket"
        elif data.get("step") == "description":
            data.update(description=message[:2000], step="module")
            reply = "Which module or form is affected?" if language == "en" else "តើម៉ូឌុល ឬទម្រង់ណាដែលមានបញ្ហា?"
            state.workflow_data, status = json.dumps(data), "collecting_ticket"
        elif data.get("step") == "module":
            data.update(module=message[:150], step="confirm")
            reply = (f"Please review:\n- Category: {data['category']}\n- Description: {data['description']}\n- Module: {data['module']}\nReply Yes to save this demo support ticket, or No to cancel." if language == "en" else f"សូមពិនិត្យ៖\n- ប្រភេទ៖ {data['category']}\n- ពិពណ៌នា៖ {data['description']}\n- ម៉ូឌុល៖ {data['module']}\nឆ្លើយ Yes ដើម្បីរក្សាទុកសំណើសាកល្បង ឬ No ដើម្បីបោះបង់។")
            state.workflow_data, status = json.dumps(data), "awaiting_confirmation"
        else:
            state.workflow, state.workflow_data = None, "{}"
            reply = "The support request flow was reset. Say “request IT support” to start again." if language == "en" else "ដំណើរការសំណើជំនួយត្រូវបានកំណត់ឡើងវិញ។ សូមសរសេរ request IT support ដើម្បីចាប់ផ្តើមម្តងទៀត។"
    elif intent in {"REQUEST_CHANGE", "CHANGE_STATUS", "EDIT_REQUEST"} and re.search(r"\b(how do i|how can i|can i|what steps|instructions|where can i)\b", message.casefold()):
        state.workflow, state.workflow_data = "change_request", json.dumps({"step":"choose","intent":intent,"confidence":confidence})
        reply = "Are you looking for instructions to make this change yourself, or would you like to submit a support request for the support team to handle?" if language == "en" else "តើអ្នកចង់បានការណែនាំដើម្បីកែប្រែដោយខ្លួនឯង ឬចង់ដាក់សំណើឱ្យក្រុមជំនួយដោះស្រាយ?"
        status = "awaiting_support_choice"
    elif intent in {"CHANGE_STATUS", "EDIT_REQUEST"} and _explicit_change_request(message):
        reply = "I’ll open the structured support request form. The support team will review it; no production data will be changed automatically." if language == "en" else "ខ្ញុំនឹងបើកទម្រង់សំណើជំនួយ។ ក្រុមជំនួយនឹងពិនិត្យសំណើ ហើយប្រព័ន្ធមិនកែប្រែទិន្នន័យពិតដោយស្វ័យប្រវត្តិទេ។"
        status = "support_form"
    elif intent == "REQUEST_CHANGE":
        reply = "I’ll open the structured support request form. The support team will review it; no production data will be changed automatically." if language == "en" else "ខ្ញុំនឹងបើកទម្រង់សំណើជំនួយ។ ក្រុមជំនួយនឹងពិនិត្យសំណើ ហើយប្រព័ន្ធមិនកែប្រែទិន្នន័យពិតដោយស្វ័យប្រវត្តិទេ។"
        status = "support_form"
    elif intent in {"CHANGE_STATUS", "EDIT_REQUEST"}:
        state.workflow, state.workflow_data = "change_request", json.dumps({"step":"choose","intent":intent,"confidence":confidence})
        reply = "Are you looking for instructions to make this change yourself, or would you like to submit a support request for the support team to handle?" if language == "en" else "តើអ្នកចង់បានការណែនាំដើម្បីកែប្រែដោយខ្លួនឯង ឬចង់ដាក់សំណើឱ្យក្រុមជំនួយដោះស្រាយ?"
        status = "awaiting_support_choice"
    elif intent == "REQUEST_SUPPORT" and re.search(r"\b(i want to (open|create|submit|request)|i need (it )?support|i need help from it|please (open|create|submit)|start (a )?(support|it) request|create (a )?(support|it) ticket|request (it )?support( ticket)?)\b|ចង់ស្នើសុំ", message.casefold()):
        state.workflow, state.workflow_data = "support", json.dumps({"step":"category"})
        reply = "What type of issue are you experiencing? (Login, System error, Form submission, Access, or Other)" if language == "en" else "តើអ្នកកំពុងជួបបញ្ហាប្រភេទណា? (ចូលប្រព័ន្ធ កំហុសប្រព័ន្ធ ដាក់ស្នើទម្រង់ សិទ្ធិ ឬផ្សេងៗ)"
        status = "collecting_ticket"
    elif intent == "UNKNOWN" or confidence < CONFIDENCE_THRESHOLD:
        reply = "I’m not sure I understood. Could you rephrase or choose a suggested question?" if language == "en" else "ខ្ញុំមិនទាន់យល់ច្បាស់ទេ។ សូមសរសេរឡើងវិញ ឬជ្រើសសំណួរដែលបានណែនាំ។"
        status = "clarification"
    else:
        reply = get_answer(db, intent, language) or ("I don’t have guidance for that yet. Please contact IT support." if language == "en" else "ខ្ញុំមិនទាន់មានការណែនាំនេះទេ។ សូមទាក់ទង IT។")

    db.add(ChatMessage(session_id=session_id, message=message, predicted_intent=intent, confidence=confidence,
                       response=reply, language=language, status=status))
    db.commit()
    saved = db.query(ChatMessage).filter_by(session_id=session_id).order_by(ChatMessage.id.desc()).first()
    workflow_state = json.loads(state.workflow_data or "{}") if state.workflow else {}
    return {"session_id":session_id,"intent":intent,"confidence":round(confidence,4),"language":language,
            "answer":reply,"status":status,"message_id":saved.id,
            "workflow_step":workflow_state.get("step"),"ticket":ticket_details}
