# AI Video Creator

Autonomous scaffold for an AI-guided video amalgamation platform. The dashboard lets
creators register, launch or schedule video requests, and relies on an agent-driven
pipeline to script, source media, narrate, and assemble short-form explainers.

## Highlights
- Web dashboard (Streamlit) with in-memory onboarding and preferences
- Trend insights and SEO cues to inspire high-performing topics
- Task queue supporting immediate runs or scheduled execution windows
- Agentic pipeline coordinating script generation, media sourcing, narration, and assembly
- Metrics hooks and attribution surfaces ready for future analytics integrations

## Local Quick Start
1. `python -m venv venv && source venv/bin/activate`
2. `pip install -r requirements.txt`
3. `cd src && streamlit run ai_video_creator.py`
4. Register a local account, set preferences, and launch a task

## Environment Variables (optional)
Store values in `.env` alongside the repository root.

| Variable       | Purpose                          |
| -------------- | -------------------------------- |
| `UNSPLASH_KEY` | Enable high-quality photo search |
| `PEXELS_KEY`   | Enable stock video sourcing      |
| `NGROK_TOKEN`  | Enable secure public dashboard   |

Without API keys the scaffold falls back to generated placeholder assets.

## Architecture Overview
```
src/
├── ai_video_creator.py  # Streamlit dashboard and user flows
├── agents.py            # Agent implementations orchestrating the pipeline
├── core/
│   ├── models.py        # Domain models and pipeline context
│   └── pipeline.py      # High-level video pipeline invoking agents
├── services/
│   ├── assembly.py      # Narration + video assembly helpers
│   ├── auth.py          # In-memory user registry (prototype only)
│   ├── media.py         # Media planning and sourcing logic
│   ├── metrics.py       # Performance tracking stubs
│   ├── scheduling.py    # Lightweight task scheduler
│   ├── scripting.py     # Script generation and segmentation
│   └── trends.py        # Trend discovery + SEO guidance
└── __init__.py          # Logging + environment helpers
```

## Next Steps
- Persist users, tasks, and metrics to a real database
- Swap placeholders for production-grade scheduling and worker execution
- Enrich trend inputs with live social/SEO data sources
- Add user-specified voice personas and brand style controls
- Harden asset sourcing logic with caching, retries, and safety checks
- Prepare deployment blueprint for the target cloud architecture
