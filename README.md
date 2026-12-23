# Email Agent

An assistant that reads Gmail, classifies emails and proposes draft replies.
Nothing is saved to Gmail without human approval, and nothing is ever sent.

## Features
- Reads the latest inbox emails (spam is ignored)
- Classifies them: urgent, reply needed, meeting, newsletter, ignore
- Writes draft replies for meeting requests and emails needing a reply
- Accept or Refuse each draft in a Streamlit page

```mermaid
flowchart TD
    G[Gmail inbox] -->|fetch latest emails, spam ignored| M[Already-processed check]
    M -->|new emails only| T[Triage node: LLM classifies the email]
    T -->|meeting or reply needed| R[Reply node: LLM writes a draft]
    T -->|urgent, newsletter, ignore| E1[End]
    R --> A[Approval node: graph pauses]
    A -->|Accept| D[Create Gmail draft]
    A -->|Refuse| E2[End]
    D --> E3[End]
    U[Streamlit page] -.->|shows the draft, resumes the graph| A
```

## Tech
Python, LangGraph, Gmail API (OAuth), OpenRouter, Streamlit

## Setup
1. `pip install langgraph openai python-dotenv streamlit google-api-python-client google-auth-oauthlib`
2. Add your Google OAuth file as `credentials.json`
3. Create `.env` with `OPENROUTER_API_KEY=your_key`
4. Run `streamlit run app.py`

## Safety
- Human approval before any draft is created
- Email content is treated as untrusted. One simple prompt injection test passed, which does not prove the agent is secure.

## Limitations
- No calendar integration
- Urgent emails are classified but get no draft
- Pending approvals are lost if the app restarts
- Email content is sent to an external AI model through OpenRouter