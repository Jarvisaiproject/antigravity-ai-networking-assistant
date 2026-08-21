# System Architecture — ANTIGRAVITY

```
                              ┌─────────────────────────────────────────┐
                              │          HOME SCREEN MODE CHOICE        │
                              │   [ 👤 MANUAL ]    │   [ 🤖 AUTOMATE ]  │
                              └──────────┬─────────────────┬────────────┘
                                         │                 │
                         ┌───────────────┴───┐         ┌───┴────────────────────────┐
                         ▼                   ▼         ▼                            ▼
                 Onboarding & Filter     Discover   Automation Setup        Dedicated Live
                   Manual Dashboard     Candidates     Criteria            Automation Dashboard
                         │                   │         │                            │
                         └─────────┬─────────┘         └─────────────┬──────────────┘
                                   ▼                                 ▼
                         Candidate Review Card              Autonomous Task Engine
                       Save/Skip/Next & Message             Session State & Task Queue
                                   │                                 │
                                   └───────────────┬─────────────────┘
                                                   ▼
                                   FastAPI Backend & SQLAlchemy DB
                                   AI Services & Activity Audit Log
```

## Core Layers
1. **Frontend Presentation**: Responsive SPA with Tailwind CSS.
2. **FastAPI Application & API Gateway**: Routers for all networking domains.
3. **AI Services Suite**: Analyzer, Match Engine, Message Generator, Reply Assistant, Follow-up Assistant, Automation Controller.
4. **Task Execution Engine**: Queue manager, Executor, Engine.
5. **Persistence Layer**: SQLite database + SQLAlchemy ORM.
