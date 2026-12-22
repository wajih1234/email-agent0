import streamlit as st
from langgraph.types import Command

from gmail_client import get_service, fetch_emails
from graph_email import graph

# main_graph.py lance son traitement dès l'import : on copie donc ces 2 fonctions
import json
import os

PROCESSED_FILE = "processed_graph.json"


def load_processed():
    if os.path.exists(PROCESSED_FILE):
        with open(PROCESSED_FILE) as f:
            return set(json.load(f))
    return set()


def mark_processed(email_id):
    ids = load_processed()
    ids.add(email_id)
    with open(PROCESSED_FILE, "w") as f:
        json.dump(list(ids), f)


def load_emails():
    service = get_service()
    processed = load_processed()
    items = []
    for e in fetch_emails(service, max_results=5):
        if e["id"] in processed:
            items.append({**e, "category": "-", "draft": None, "status": "déjà traité"})
            continue
        config = {"configurable": {"thread_id": e["id"]}}
        result = graph.invoke({
            "sender": e["from"],
            "subject": e["subject"],
            "body": e["body"],
            "to": e["from"],
            "thread_id": e["thread_id"],
        }, config)
        item = {**e, "category": result["category"], "draft": None, "status": "aucun brouillon"}
        if "__interrupt__" in result:
            item["draft"] = result["__interrupt__"][0].value["draft"]
            item["status"] = "en attente"
        else:
            mark_processed(e["id"])
        items.append(item)
    return items


def decide(item, answer):
    if item["status"] != "en attente":  # évite de créer deux brouillons
        return
    config = {"configurable": {"thread_id": item["id"]}}
    graph.invoke(Command(resume=answer), config)
    mark_processed(item["id"])
    item["status"] = "brouillon créé" if answer == "oui" else "refusé"


st.title("Mon agent email")

if st.button("Charger les emails"):
    with st.spinner("Lecture, classement et rédaction..."):
        st.session_state["emails"] = load_emails()

for item in st.session_state.get("emails", []):
    with st.container(border=True):
        st.caption(f"Catégorie : {item['category']} | {item['status']}")
        st.text(item["subject"])
        st.text(item["from"])
        with st.expander("Voir le message"):
            st.text(item["body"])
        if item["status"] == "en attente":
            st.markdown("**Brouillon proposé**")
            st.text(item["draft"])
            col1, col2 = st.columns(2)
            col1.button("Accepter", key=f"ok_{item['id']}", on_click=decide, args=(item, "oui"))
            col2.button("Refuser", key=f"no_{item['id']}", on_click=decide, args=(item, "non"))