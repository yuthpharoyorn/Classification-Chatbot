import csv
import io
import os
from pathlib import Path
from openpyxl import load_workbook
from zipfile import BadZipFile

MAX_IMPORT_BYTES = int(os.getenv("SUPPORT_IMPORT_MAX_BYTES", str(5 * 1024 * 1024)))
MAX_IMPORT_ROWS = int(os.getenv("SUPPORT_MAX_AFFECTED_USERS", "1000"))
REQUIRED_COLUMNS = {
    "user id": "user_identifier", "userid": "user_identifier", "employee id": "user_identifier",
    "field to change": "field_name", "field": "field_name",
    "current value": "current_value", "requested new value": "requested_value", "new value": "requested_value",
    "reason": "reason", "explanation": "reason", "reason / explanation": "reason"
}

def _cell(value):
    return "" if value is None else str(value).strip()

def _parse(file_name: str, content: bytes):
    suffix = Path(file_name).suffix.casefold()
    if suffix == ".csv":
        text = content.decode("utf-8-sig")
        reader = csv.reader(io.StringIO(text))
        return list(reader)
    if suffix == ".xlsx":
        workbook = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
        sheet = workbook.active
        rows = list(sheet.iter_rows(values_only=True))
        workbook.close()
        return [list(row) for row in rows]
    raise ValueError("Upload a .csv or .xlsx file")

def preview_bulk_changes(file_name: str, content: bytes):
    if len(content) > MAX_IMPORT_BYTES:
        raise ValueError(f"Bulk file exceeds the {MAX_IMPORT_BYTES // (1024 * 1024)} MB limit")
    try:
        raw_rows = _parse(file_name, content)
    except (UnicodeDecodeError, csv.Error, OSError, ValueError, BadZipFile) as exc:
        raise ValueError(f"Could not read the bulk file: {exc}") from exc
    if not raw_rows:
        raise ValueError("The bulk file is empty")
    header = [_cell(value).casefold().replace("_", " ") for value in raw_rows[0]]
    columns = {REQUIRED_COLUMNS[name]: index for index, name in enumerate(header) if name in REQUIRED_COLUMNS}
    missing = [name for name in ("user_identifier", "field_name", "current_value", "requested_value") if name not in columns]
    if missing:
        labels = {"user_identifier":"User ID", "field_name":"Field to change", "current_value":"Current value", "requested_value":"Requested new value"}
        raise ValueError("Missing required columns: " + ", ".join(labels[key] for key in missing))
    data_rows = raw_rows[1:]
    if len(data_rows) > MAX_IMPORT_ROWS:
        raise ValueError(f"Bulk file exceeds the {MAX_IMPORT_ROWS} row limit")

    valid, errors, seen, pair_values = [], [], set(), {}
    duplicates = 0
    for row_number, raw in enumerate(data_rows, start=2):
        vals = [_cell(value) for value in raw]
        row = {key: vals[idx] if idx < len(vals) else "" for key, idx in columns.items()}
        row_errors = []
        if not any(row.values()):
            row_errors.append("Row is empty")
        if not row["user_identifier"]:
            row_errors.append("User ID is required")
        if not row["field_name"]:
            row_errors.append("Field to change is required")
        if not row["requested_value"] and not row.get("reason"):
            row_errors.append("Requested new value or reason / explanation is required")
        exact = tuple(row.get(key, "") for key in ("user_identifier", "field_name", "current_value", "requested_value", "reason"))
        pair = (row["user_identifier"].casefold(), row["field_name"].casefold())
        if not row_errors and exact in seen:
            duplicates += 1
            row_errors.append("Duplicate row")
        elif not row_errors and pair in pair_values and pair_values[pair] != exact:
            row_errors.append("Conflicting changes for the same user and field")
        if row_errors:
            errors.append({"row":row_number,"errors":row_errors,"data":row})
            continue
        seen.add(exact); pair_values[pair] = exact
        valid.append(row)
    affected = {row["user_identifier"] for row in valid}
    return {"total_rows":len(data_rows),"valid_rows":len(valid),"invalid_rows":len(errors),
            "duplicate_rows":duplicates,"affected_users_count":len(affected),
            "requested_changes_count":len(valid),"rows":valid,"errors":errors,
            "can_submit":len(errors) == 0 and len(valid) > 0}
