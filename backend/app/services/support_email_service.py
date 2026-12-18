import os
import smtplib
from email.message import EmailMessage

def send_support_notification(request, users, changes, attachments):
    host = os.getenv("SMTP_HOST", "").strip()
    recipient = os.getenv("SUPPORT_TEAM_EMAIL", "").strip()
    sender = os.getenv("MAIL_FROM", "").strip() or os.getenv("SMTP_USERNAME", "").strip()
    if not host or not recipient or not sender:
        raise RuntimeError("Email notification is not configured (SMTP_HOST, SUPPORT_TEAM_EMAIL, MAIL_FROM)")
    lines = [
        f"Support reference: {request.support_reference}", f"Category: {request.category}",
        f"Workflow request ID: {request.workflow_request_id or 'Not applicable'}", f"Summary: {request.summary}",
        f"Description: {request.description}", f"Affected users: {len(users)}", "Requested changes:"
    ]
    for change in changes[:30]:
        target = "all affected users" if change["applies_to_all"] else ", ".join(change["affected_user_ids"])
        lines.append(f"- {change['field_name']}: {change.get('current_value') or '(not provided)'} -> {change.get('requested_value') or '(see explanation)'}; users: {target}; reason: {change.get('reason') or '(none)'}")
    if len(changes) > 30:
        lines.append(f"... and {len(changes)-30} additional changes. Review the internal request record.")
    if len(users) > 30:
        lines.append("First affected users: " + ", ".join(user["user_identifier"] for user in users[:30]) + "; full list is stored with the request.")
    else:
        lines.append("Affected users: " + (", ".join(user["user_identifier"] for user in users) or "None listed"))
    if attachments:
        lines.append("Attachments stored securely: " + ", ".join(item["original_filename"] for item in attachments))
    lines.extend([f"Submitted: {request.created_at}", "The change has not been performed. Support review is required."])
    mail = EmailMessage()
    safe_summary = " ".join(request.summary.splitlines())
    mail["Subject"] = f"Support request {request.support_reference}: {safe_summary}"
    mail["From"], mail["To"] = sender, recipient
    mail.set_content("\n".join(lines))
    port = int(os.getenv("SMTP_PORT", "587"))
    timeout = float(os.getenv("SMTP_TIMEOUT_SECONDS", "10"))
    with smtplib.SMTP(host, port, timeout=timeout) as client:
        if os.getenv("SMTP_USE_TLS", "true").casefold() == "true":
            client.starttls()
        username, password = os.getenv("SMTP_USERNAME", ""), os.getenv("SMTP_PASSWORD", "")
        if username:
            client.login(username, password)
        client.send_message(mail)
