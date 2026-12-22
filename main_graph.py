from langgraph.types import Command
from gmail_client import get_service, fetch_emails
from graph_email import graph
import json
import os


PROCESSED_FILE = "processed_graph.json"


def load_processed():
    if os.path.exists(PROCESSED_FILE):
        with open(PROCESSED_FILE) as f:
            return set(json.load(f))
    return set()


def save_processed(ids):
    with open(PROCESSED_FILE, "w") as f:
        json.dump(list(ids), f)

service = get_service()
emails = fetch_emails(service, max_results=5)
processed = load_processed()
for e in emails:
    if e["id"] in processed:
        continue
    config = {"configurable": {"thread_id": e["id"]}}
    result = graph.invoke({
        "sender": e["from"],
        "subject": e["subject"],
        "body": e["body"],
        "to": e["from"],
        "thread_id": e["thread_id"],
    }, config)
    print(f"[{result['category']}] {e['body'][:50]!r}")
    if "__interrupt__" in result:
        print("Brouillon proposé :")
        print(result["__interrupt__"][0].value["draft"])
        answer = input("Créer ce brouillon dans Gmail ? (oui/non) : ")
        graph.invoke(Command(resume=answer), config)
        print("   ->", "brouillon créé" if answer.strip().lower() == "oui" else "rien créé")
    processed.add(e["id"])
    save_processed(processed)