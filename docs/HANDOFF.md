# DEVELOPER HANDOFF GUIDE — ANTIGRAVITY

Welcome to the **ANTIGRAVITY AI Networking Assistant** codebase! This document provides a complete map of the project architecture, file locations, state mechanics, and extension guides for incoming developers.

---

## 1. Executive Summary

ANTIGRAVITY is a production-ready AI Networking Assistant web application featuring **EXACTLY TWO** primary modes:

1. **`👤 MANUAL MODE`**: Step-by-step user-controlled pipeline.
2. **`🤖 AUTOMATE MODE`**: Autonomous background task engine triggered by `🚀 START AI`.

---

## 2. Codebase Map

| Feature / Subsystem | Location |
| :--- | :--- |
| **Frontend Code** | `src/static/index.html` |
| **FastAPI App Assembly** | `src/main.py` |
| **Database Models (17 Entities)** | `src/database/models.py` |
| **Database Session & Seed Data** | `src/database/session.py`, `src/database/seed.py` |
| **Pydantic Schemas** | `src/schemas/` |
| **AI Service Suite** | `src/services/ai/` (`analyzer.py`, `matcher.py`, `generator.py`, `reply_assistant.py`, `followup_assistant.py`, `automation_controller.py`) |
| **AI Prompts** | `src/services/ai/prompts/` |
| **Autonomous Task Engine** | `src/services/automation/` (`queue.py`, `executor.py`, `engine.py`) |
| **CSV Importer** | `src/services/csv_importer.py` |
| **Integration Manager** | `src/services/integration_manager.py` |
| **Analytics Service** | `src/services/analytics_service.py` |
| **API Endpoints** | `src/api/` (`auth.py`, `onboarding.py`, `candidates.py`, `messages.py`, `conversations.py`, `followups.py`, `automation.py`, `imports.py`, `integrations.py`, `analytics.py`) |
| **Test Suite** | `tests/` |

---

## 3. Key Architectural Decisions

### A. Strict Two-Mode Isolation
The application root router strictly enforces **MANUAL** and **AUTOMATE** as the ONLY primary operating modes.

### B. Pause / Resume / Cancel Mechanics
- **Pause**: Prevents pickup of next pending task; preserves current state.
- **Resume**: Continues execution from remaining `PENDING` tasks without duplicating past work.
- **Cancel**: Emits cancellation signal, safely stops active task, flushes database transaction, logs cancellation, transitions status to `CANCELLED`.

### C. External Action Boundaries
- All outreach message generation produces actionable drafts and prompts `"USER ACTION REQUIRED: Open supported external workflow and send the message yourself."`
- The system never claims an external action succeeded unless verified by an official integration.

---

## 4. Local Execution & Testing

```bash
# Run FastAPI server
uv run uvicorn src.main:app --host 127.0.0.1 --port 8000 --reload

# Run full test suite
uv run pytest
```
