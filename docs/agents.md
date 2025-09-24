# Agent Flow

The orchestrator coordinates a four-stage pipeline:

1. **ScriptAgent** – Generates or enhances the narrative, segments it into beats,
   and annotates SEO hints used downstream.
2. **MediaAgent** – Plans required assets per segment, sourcing from public APIs
   (Unsplash / Pexels) or generating lightweight placeholders for local prototyping.
3. **AssemblyAgent** – Produces narration aligned with user preferences and
   stitches media into a short-form 16:9 video with on-screen overlays.
4. **MetricsAgent** – Captures basic performance estimates and feeds the
   monitoring layer for later analytics and A/B improvements.

Each agent receives the shared `PipelineContext`, enabling a modular upgrade path
for more specialized behaviours (e.g., RAG-enhanced scripting, multimodal search,
quality assurance agents) as the platform matures toward cloud deployment.
