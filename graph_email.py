from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from triage import classify_email
from reply import write_reply
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import MemorySaver
from gmail_client import get_service, create_draft

class State(TypedDict):
    sender: str
    subject: str
    body: str
    category: str
    draft: str
    decision: str
    to: str
    thread_id: str


def triage_node(state: State):
    category = classify_email(state["sender"], state["subject"], state["body"])
    return {"category": category}


def reply_node(state: State):
    draft = write_reply(state["sender"], state["subject"], state["body"])
    return {"draft": draft}

def approval_node(state: State):
    decision = interrupt({"draft": state["draft"]})
    return {"decision": decision}

def save_draft_node(state: State):
    if state["decision"].strip().lower() == "oui":
        create_draft(get_service(), state["to"], "Re: " + state["subject"], state["draft"], state.get("thread_id"))
    return {"decision": state["decision"]}

def route_after_triage(state: State):
    category = state["category"].lower().replace("é", "e")
    if category in ("reunion", "reponse_necessaire"):
        return "reply"
    return END

builder = StateGraph(State)
builder.add_node("triage", triage_node)
builder.add_node("reply", reply_node)
builder.add_edge(START, "triage")
builder.add_conditional_edges("triage", route_after_triage, {"reply": "reply", END: END})
builder.add_node("approval", approval_node)
builder.add_edge("reply", "approval")
builder.add_node("save_draft", save_draft_node)
builder.add_edge("approval", "save_draft")
builder.add_edge("save_draft", END)
graph = builder.compile(checkpointer=MemorySaver())

