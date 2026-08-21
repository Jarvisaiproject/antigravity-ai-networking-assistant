# Database Entity Schemas — ANTIGRAVITY

The database uses SQLite with SQLAlchemy ORM and manages 17 relational entities:

1. **`users`**: Core user accounts.
2. **`user_preferences`**: Profile details, skills, country, city, target roles, target companies.
3. **`networking_goals`**: Multi-select networking goals.
4. **`candidate_profiles`**: Candidate background info, skills, experience, location, source.
5. **`candidate_sources`**: Ingestion channels (CSV Import, Manual Entry, Official API).
6. **`candidate_scores`**: Multi-factor AI score breakdown and factual rationale.
7. **`saved_candidates`**: Pipeline status tracking (DISCOVERED → REVIEWING → SAVED → APPROVED → CONTACTED → CONNECTED → CONVERSATION → FOLLOW_UP → COMPLETED).
8. **`message_drafts`**: AI-generated personalized outreach drafts and approval states.
9. **`conversations`**: Active conversation state and candidate message log.
10. **`conversation_messages`**: Chat history entries.
11. **`followups`**: Scheduled follow-up touchpoint reminders.
12. **`activities`**: Real-time activity log stream.
13. **`automation_sessions`**: Autonomous AI session state, metrics, usage limits.
14. **`automation_tasks`**: Granular task queue items (PENDING, RUNNING, COMPLETED, FAILED, CANCELLED).
15. **`integrations`**: Integration provider registry.
16. **`integration_permissions`**: Explicit permission mappings.
17. **`audit_logs`**: System security audit logs.
