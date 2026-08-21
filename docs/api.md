# API Specification — ANTIGRAVITY

## Authentication & Onboarding
- `GET /api/auth/me` — Current user profile
- `POST /api/onboarding/preferences` — Save profile & networking goals
- `GET /api/onboarding/preferences` — Retrieve onboarding preferences

## Candidate Management
- `GET /api/candidates` — Filter & discover candidates with AI match scores
- `GET /api/candidates/{id}` — Candidate details & breakdown
- `POST /api/candidates/{id}/status` — Update candidate pipeline status

## Message Generation & Approvals
- `POST /api/messages/generate` — Generate draft message with tone modifiers
- `POST /api/messages/approve` — Approve draft (Triggers `"USER ACTION REQUIRED"`)
- `POST /api/messages/{draft_id}/mark-sent` — Mark message as sent by user

## Conversations & Follow-Ups
- `GET /api/conversations` — Active conversations board
- `POST /api/conversations/{id}/message` — Add message to history
- `POST /api/conversations/reply-suggest` — AI reply assistant
- `GET /api/followups` — Pending follow-ups table

## Automation Engine
- `POST /api/automation/start` — Start autonomous AI session (`🚀 START AI`)
- `POST /api/automation/{session_id}/step` — Execute next task queue item
- `GET /api/automation/active` — Active session status
- `POST /api/automation/{session_id}/pause` — Pause session
- `POST /api/automation/{session_id}/resume` — Resume session
- `POST /api/automation/{session_id}/cancel` — Cancel session
- `GET /api/automation/activities` — Real-time activity log stream

## CSV Importer & Integrations & Analytics
- `POST /api/imports/csv/preview` — Validate & preview CSV upload
- `POST /api/imports/csv/confirm` — Import valid candidates
- `GET /api/integrations` — Integrations list & permissions
- `GET /api/analytics/summary` — Real-time analytics metrics
