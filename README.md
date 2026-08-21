# ANTIGRAVITY — Production-Ready AI Networking Assistant

**ANTIGRAVITY** is a full-featured, production-ready AI Networking Assistant web application designed to help professional users discover candidate profiles, analyze relevance, calculate AI match scores, review candidates, generate personalized networking outreach, manage multi-turn conversations, provide reply suggestions, schedule follow-ups, and run autonomous AI workflows.

---

## 🌟 Two Primary Modes

The application features **EXACTLY TWO** primary operating modes accessible directly from the home screen:

### 1. 👤 MANUAL MODE
*The user controls every step of the process.*
- **Workflow**: Criteria Definition → Candidate Discovery → Single-Candidate Card Review → AI Match Score & Explanation → Save/Skip/Next → Personalized Message Generation with Tone Modifiers → User Approval → Legitimate External Action Boundary (`"USER ACTION REQUIRED: Open supported external workflow and send the message yourself."`) → Mark Sent → Conversation & Reply Assistant → Follow-up Touchpoints → Pipeline Analytics.

### 2. 🤖 AUTOMATE MODE
*AI autonomously executes internal application workflows after explicit user trigger.*
- **Workflow**: Automation Setup → **`🚀 START AI`** → Autonomous Task Queue Processing → Dedicated Live Automation Dashboard → Real-Time Activity Log Stream → Usage Limit Enforcer → Safe **`PAUSE`**, **`RESUME`**, and **`CANCEL`** Controls.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.12 / 3.14, FastAPI, Uvicorn
- **Database & ORM**: SQLite, SQLAlchemy ORM (17 relational entities)
- **Data Schemas**: Pydantic v2
- **Task Queue**: Internal persistent asynchronous task engine
- **Frontend**: HTML5, Tailwind CSS, Alpine.js / Modern JS ES Modules
- **Package Manager**: `uv`
- **Testing**: `pytest`, `pytest-asyncio`, `httpx`

---

## 🚀 Quickstart & Local Setup

### 1. Prerequisites
- Python 3.10+ installed or managed via `uv`.

### 2. Install Dependencies
```bash
uv sync
```

### 3. Seed Database & Start Server
```bash
uv run uvicorn src.main:app --host 127.0.0.1 --port 8000 --reload
```

### 4. Access Web UI
Open your browser at `http://127.0.0.1:8000` to access the ANTIGRAVITY interface.

---

## 🧪 Running Tests

Execute the full automated test suite:
```bash
uv run pytest
```

---

## 🔒 Security & External Boundaries

- **No Unauthorized Scraping or Credential Handling**: Does not execute unauthorized browser automation or harvest credentials.
- **External Action Boundaries**: When an outreach message is approved, the system generates an actionable draft and prompts `"USER ACTION REQUIRED"`.

---

## 📚 Detailed Documentation

- [`docs/architecture.md`](file:///d:/LINKDIN%20AUTOMATE/docs/architecture.md) — System Architecture & Component Interactions
- [`docs/database.md`](file:///d:/LINKDIN%20AUTOMATE/docs/database.md) — Relational Entity Schemas
- [`docs/api.md`](file:///d:/LINKDIN%20AUTOMATE/docs/api.md) — API Endpoint Reference
- [`docs/ai-system.md`](file:///d:/LINKDIN%20AUTOMATE/docs/ai-system.md) — AI Service Suite & Prompts
- [`docs/integrations.md`](file:///d:/LINKDIN%20AUTOMATE/docs/integrations.md) — Supported Integrations & Permissions
- [`docs/deployment.md`](file:///d:/LINKDIN%20AUTOMATE/docs/deployment.md) — Production Deployment Instructions
- [`docs/HANDOFF.md`](file:///d:/LINKDIN%20AUTOMATE/docs/HANDOFF.md) — Complete Developer Handoff Guide
