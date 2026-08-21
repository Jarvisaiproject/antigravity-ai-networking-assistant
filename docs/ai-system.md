# AI System Architecture — ANTIGRAVITY

## AI Responsibilities & Modular Architecture
AI responsibilities are strictly separated across specialized modules in `src/services/ai/`:

1. **`AIProfileAnalyzer`** (`analyzer.py`): Parses candidate background, verified skills, and summary.
2. **`AIMatchEngine`** (`matcher.py`): Multi-factor scoring across Field (20%), Skills (25%), Role (20%), Industry (15%), Experience (10%), Location (10%). Outputs score % and factual rationale.
3. **`AIMessageGenerator`** (`generator.py`): Personalized outreach message generator with tone modifiers (`Natural`, `Shorter`, `More Casual`, `More Professional`).
4. **`AIReplyAssistant`** (`reply_assistant.py`): Context-aware reply generator for received candidate messages.
5. **`AIFollowUpAssistant`** (`followup_assistant.py`): 7-day touchpoint recommendation scheduler.
6. **`AIAutomationController`** (`automation_controller.py`): Autonomous workflow coordinator executing queue tasks without manual intervention.

## Prompts Location
All prompt templates are stored in `src/services/ai/prompts/`.
