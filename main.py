import json
import os

from gmail_client import get_service, fetch_emails, create_draft
from triage import classify_email
from reply import write_reply

PROCESSED_FILE = "processed.json"


def load_processed():
    if os.path.exists(PROCESSED_FILE):
        with open(PROCESSED_FILE) as f:
            return set(json.load(f))
    return set()


def save_processed(ids):
    with open(PROCESSED_FILE, "w") as f:
        json.dump(list(ids), f)


service = get_service()
processed = load_processed()
emails = fetch_emails(service, max_results=5)

for e in emails:
    if e["id"] in processed:
        continue
    category = classify_email(e["from"], e["subject"], e["body"])
    print(f"[{category}] {e['body'][:60]!r}  <-  {e['from']}")
    if category in ("reunion", "reponse_necessaire"):
        text = write_reply(e["from"], e["subject"], e["body"])
        create_draft(service, e["from"], "Re: " + e["subject"], text, e["thread_id"])
        print("   -> brouillon créé")
    processed.add(e["id"])

save_processed(processed)