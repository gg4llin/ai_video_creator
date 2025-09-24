"""Streamlit dashboard scaffold for the autonomous AI video creator."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta

import streamlit as st

from __init__ import logger
from core.models import TaskStatus, User, UserPreferences, VideoTask
from core.pipeline import pipeline
from services.auth import auth_service
from services.scheduling import scheduler
from services.trends import fetch_trending_topics, recommend_video_length

st.set_page_config(page_title="AI Video Creator", layout="wide")


def _init_session_state() -> None:
    if "user" not in st.session_state:
        st.session_state["user"]: User | None = None
    if "tasks" not in st.session_state:
        st.session_state["tasks"]: dict[str, VideoTask] = {}


def _render_auth_ui() -> None:
    with st.sidebar:
        st.markdown("### Join / Login")
        auth_mode = st.radio("Mode", ["Login", "Register"], horizontal=True)
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        email = st.text_input("Email") if auth_mode == "Register" else ""
        if st.button(auth_mode):
            try:
                if auth_mode == "Register":
                    user = auth_service.register(username=username, email=email, password=password)
                    st.success("Account created. You can now login.")
                else:
                    user = auth_service.authenticate(username=username, password=password)
                    if user:
                        st.session_state["user"] = user
                        st.success(f"Welcome back, {user.username}!")
                    else:
                        st.error("Invalid credentials")
            except Exception as exc:
                st.error(str(exc))


def _render_preferences_panel(user: User) -> None:
    with st.sidebar:
        st.markdown("### Preferences")
        prefs = user.preferences
        voice_options = [
            "neutral-explainer",
            "friendly-guide",
            "motivational-coach",
            "storyteller",
        ]
        voice_index = voice_options.index(prefs.voice_profile) if prefs.voice_profile in voice_options else 0
        prefs.voice_profile = st.selectbox("Voice persona", voice_options, index=voice_index)
        platform_options = ["youtube_shorts", "tiktok", "instagram_reels", "linkedin"]
        if prefs.target_platform not in platform_options:
            prefs.target_platform = platform_options[0]
        prefs.target_platform = st.selectbox(
            "Target platform",
            platform_options,
            index=platform_options.index(prefs.target_platform),
        )
        prefs.preferred_duration_seconds = st.slider(
            "Target length (seconds)",
            30,
            240,
            value=prefs.preferred_duration_seconds
            or recommend_video_length(prefs.target_platform),
        )
        prefs.auto_generate_script = st.checkbox(
            "Auto-generate script", value=prefs.auto_generate_script
        )
        prefs.auto_generate_assets = st.checkbox(
            "Auto-source media", value=prefs.auto_generate_assets
        )
        st.caption("Preferences are stored in-memory for this prototype.")


def _new_task_form(user: User) -> None:
    st.markdown("### Create a video task")
    with st.form("task-form"):
        col_topic, col_schedule = st.columns([3, 1])
        with col_topic:
            topic = st.text_input("Topic", placeholder="e.g. AI boosting sustainable fashion")
            script_input = st.text_area(
                "Optional script",
                placeholder="Paste your script or leave blank for AI generation",
                height=180,
            )
        with col_schedule:
            run_mode = st.radio("Execution", ["Run now", "Schedule"], index=0)
            schedule_time: datetime | None = None
            if run_mode == "Schedule":
                default_time = datetime.utcnow() + timedelta(hours=1)
                schedule_time = st.datetime_input("Start time", value=default_time)
        seo_notes = st.text_input(
            "SEO focus (optional)",
            placeholder="Keywords or sentiment cues for the strategy engine",
        )
        submit = st.form_submit_button("Create task")
    if submit:
        if not topic:
            st.error("Topic required")
            return
        task_id = str(uuid.uuid4())[:8]
        script_source = "auto" if not script_input.strip() else "user"
        task = VideoTask(
            id=task_id,
            owner=user.username,
            topic=topic,
            created_at=datetime.utcnow(),
            script_source=script_source,
            user_script=script_input if script_input.strip() else None,
            seo_notes={"user_hint": seo_notes} if seo_notes else {},
            scheduled_for=schedule_time,
            status=TaskStatus.SCHEDULED if schedule_time else TaskStatus.PLANNED,
        )
        st.session_state["tasks"][task_id] = task
        scheduler.add_task(task)
        if run_mode == "Run now":
            _run_task(task_id)
        else:
            st.success(f"Task {task_id} scheduled for {schedule_time} UTC")


def _run_task(task_id: str) -> None:
    user: User = st.session_state["user"]
    task = st.session_state["tasks"][task_id]
    with st.spinner(f"Running pipeline for '{task.topic}'..."):
        try:
            updated_task = pipeline.execute(task, user)
            st.session_state["tasks"][task_id] = updated_task
            scheduler.update(updated_task)
            st.success("Video generation completed")
            if updated_task.video_path:
                st.video(updated_task.video_path)
        except Exception as exc:
            task.status = TaskStatus.FAILED
            task.run_log.append(f"error: {exc}")
            scheduler.update(task)
            st.error(f"Pipeline failed: {exc}")


def _render_trend_panel() -> None:
    st.markdown("### Trending suggestions")
    ideas = fetch_trending_topics()
    for idea in ideas:
        with st.expander(f"{idea.topic} (momentum {idea.momentum_score:.2f})"):
            st.write(
                "Suggested keywords:",
                ", ".join(idea.keywords),
                "— Sentiment:",
                idea.sentiment,
            )


def _render_task_table(user: User) -> None:
    st.markdown("### Your tasks")
    tasks = scheduler.tasks_for_user(user.username)
    if not tasks:
        st.info("No tasks yet. Create one above to begin.")
        return
    for task in tasks:
        cols = st.columns([3, 2, 2, 1])
        cols[0].markdown(f"**{task.topic}**\nStatus: `{task.status}`")
        schedule_txt = (
            task.scheduled_for.strftime("%Y-%m-%d %H:%M UTC") if task.scheduled_for else "Immediate"
        )
        cols[1].write(f"Created: {task.created_at:%Y-%m-%d %H:%M UTC}\nScheduled: {schedule_txt}")
        if task.metrics_snapshot:
            cols[2].write(
                "Metrics:\n" +
                "\n".join(f"- {k}: {v:.1f}" for k, v in task.metrics_snapshot.items())
            )
        else:
            cols[2].write("Metrics: pending")
        action_col = cols[3]
        if task.status in {TaskStatus.PLANNED, TaskStatus.SCHEDULED}:
            if action_col.button("Run", key=f"run-{task.id}"):
                _run_task(task.id)
        elif task.status == TaskStatus.COMPLETED and task.video_path:
            action_col.video(task.video_path)
        else:
            action_col.write("—")


def main() -> None:
    _init_session_state()
    user: User | None = st.session_state["user"]
    st.title("Autonomous AI Video Creator")
    st.caption("Prototype dashboard – orchestrate AI-powered video generation tasks.")

    if not user:
        _render_auth_ui()
        st.info("Login or register to access the creator workspace.")
        return

    _render_preferences_panel(user)

    col_left, col_right = st.columns([2, 1])
    with col_left:
        _new_task_form(user)
        _render_task_table(user)
    with col_right:
        _render_trend_panel()


if __name__ == "__main__":
    main()
