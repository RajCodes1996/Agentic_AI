from __future__ import annotations

from datetime import date, datetime, time

import streamlit as st

from src.agent.orchestrator import ProductivityAgent
from src.llm.llm_client import LLMClient
from src.task_manager.task_service import TaskService


st.set_page_config(
    page_title="FocusFlow | Personal productivity agent",
    page_icon=":material/auto_awesome:",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def get_agent() -> ProductivityAgent:
    """Create one service graph per Streamlit process; tasks persist in SQLite."""
    return ProductivityAgent(TaskService(), LLMClient())


def minutes_label(minutes: int) -> str:
    hours, remaining = divmod(minutes, 60)
    if hours and remaining:
        return f"{hours}h {remaining}m"
    if hours:
        return f"{hours}h"
    return f"{remaining}m"


def due_label(task) -> str:
    if task.due_date is None:
        return "No deadline"
    days = (task.due_date - date.today()).days
    if days < 0:
        return f"Overdue by {abs(days)} day{'s' if abs(days) != 1 else ''}"
    if days == 0:
        return "Due today"
    if days == 1:
        return "Due tomorrow"
    return f"Due {task.due_date.strftime('%d %b')}"


def priority_lookup(agent: ProductivityAgent) -> dict[str, object]:
    return {result.task_id: result for result in agent.prioritize_tasks()}


def render_task_card(agent: ProductivityAgent, task, priorities: dict[str, object]) -> None:
    priority = priorities.get(task.id)
    level = priority.level.title() if priority else "Done"
    score = f"{priority.score}/20" if priority else "Complete"

    with st.container(border=True):
        title_col, status_col = st.columns([5, 1])
        title_col.subheader(task.title)
        status_col.badge(level, color="red" if level == "High" else "orange" if level == "Medium" else "green")

        details = [due_label(task), minutes_label(task.estimated_minutes), f"Impact {task.importance}/5", f"Urgency {task.urgency}/5"]
        st.caption(" · ".join(details))
        if task.description:
            st.write(task.description)
        if task.parent_task_id:
            st.caption("Subtask")

        action_col, score_col, delete_col = st.columns([2, 4, 1])
        if task.status == "pending":
            if action_col.button("Mark done", icon=":material/check:", key=f"complete_{task.id}"):
                agent.complete_task(task.id)
                st.rerun()
        else:
            action_col.caption("Completed")
        score_col.caption(f"Priority score: {score}")
        if delete_col.button("", icon=":material/delete:", key=f"delete_{task.id}", help=f"Delete {task.title}"):
            agent.delete_task(task.id)
            st.rerun()


def render_dashboard(agent: ProductivityAgent) -> None:
    summary = agent.get_dashboard_summary()
    pending = agent.list_tasks("pending")
    priorities = priority_lookup(agent)
    high_priority = sum(1 for result in priorities.values() if result.level == "high")
    planned_minutes = sum(task.estimated_minutes for task in pending)

    st.title("Your focus, made actionable")
    st.write("A calm command center for deciding what matters, breaking it down, and protecting time for it.")

    total_col, open_col, focus_col, time_col = st.columns(4)
    total_col.metric("All tasks", summary["total_tasks"], border=True)
    open_col.metric("Open tasks", summary["pending_tasks"], border=True)
    focus_col.metric("High-priority focus", high_priority, help="Tasks with a priority score of 15 or more.", border=True)
    time_col.metric("Work to plan", minutes_label(planned_minutes), border=True)

    st.divider()
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.subheader("Next up")
        ranked = sorted(pending, key=lambda item: priorities[item.id].score, reverse=True)
        if ranked:
            for task in ranked[:5]:
                render_task_card(agent, task, priorities)
        else:
            st.success("Your task list is clear", icon=":material/celebration:")
            st.caption("Add a task when something new needs your attention.")
    with right:
        st.subheader("Momentum")
        st.progress(summary["completion_percentage"] / 100, text=f"{summary['completion_percentage']:.0f}% complete")
        st.caption(f"{summary['completed_tasks']} of {summary['total_tasks']} tasks completed")
        st.divider()
        st.subheader("A simple daily rhythm")
        st.markdown("1. Capture what matters.\n2. Tackle the highest-impact work.\n3. Turn larger work into the next physical step.")


def render_tasks(agent: ProductivityAgent) -> None:
    st.title("Tasks")
    st.write("Capture a commitment with enough detail for your future self to act on it.")
    with st.form("create_task", clear_on_submit=True):
        title = st.text_input("Task", placeholder="For example: Prepare the client proposal")
        description = st.text_area("Notes", placeholder="What does done look like?", height=90)
        first, second, third = st.columns(3)
        estimated_minutes = first.number_input("Estimated time (minutes)", min_value=5, max_value=960, value=30, step=5)
        importance = second.select_slider("Impact", options=[1, 2, 3, 4, 5], value=3, help="1 is low impact; 5 is critical.")
        urgency = third.select_slider("Urgency", options=[1, 2, 3, 4, 5], value=3, help="1 can wait; 5 needs attention now.")
        has_deadline = st.checkbox("Add a deadline")
        due_date = st.date_input("Deadline", value=date.today(), min_value=date.today(), disabled=not has_deadline)
        submitted = st.form_submit_button("Add task", icon=":material/add:", type="primary", width="content")
    if submitted:
        try:
            agent.create_task(title=title, description=description, due_date=due_date if has_deadline else None, estimated_minutes=int(estimated_minutes), importance=importance, urgency=urgency)
        except ValueError as error:
            st.error(str(error), title="Task could not be created")
        else:
            st.success("Task added to your workspace.")

    st.divider()
    status = st.segmented_control("Show", ["Open", "Completed", "All"], default="Open", key="task_status")
    tasks = agent.list_tasks({"Open": "pending", "Completed": "completed", "All": "all"}[status or "Open"])
    priorities = priority_lookup(agent)
    if not tasks:
        st.info("No tasks match this view.", icon=":material/inbox:")
    else:
        for task in tasks:
            render_task_card(agent, task, priorities)


def render_plan(agent: ProductivityAgent) -> None:
    st.title("Plan your time")
    st.write("Build a realistic, priority-aware plan from the work you have open.")
    with st.form("schedule_form"):
        first, second, third = st.columns(3)
        plan_date = first.date_input("Plan for", value=date.today())
        start_at = second.time_input("Start at", value=time(9, 0))
        available = third.number_input("Focus time (minutes)", min_value=15, max_value=960, value=240, step=15)
        create_plan = st.form_submit_button("Generate plan", icon=":material/calendar_today:", type="primary")
    if create_plan:
        schedule = agent.generate_schedule(datetime.combine(plan_date, start_at), int(available), today=plan_date)
        st.session_state["schedule"] = schedule
        st.session_state["schedule_date"] = plan_date
    schedule = st.session_state.get("schedule")
    if not schedule:
        st.info("Choose a date and focus window, then generate a plan.", icon=":material/tips_and_updates:")
        return
    st.divider()
    used_col, free_col, deferred_col = st.columns(3)
    used_col.metric("Scheduled", minutes_label(schedule["total_scheduled_minutes"]), border=True)
    free_col.metric("Unallocated", minutes_label(schedule["remaining_minutes"]), border=True)
    deferred_col.metric("Deferred", len(schedule["unscheduled"]), border=True)
    if schedule["schedule"]:
        st.subheader("Your focus sequence")
        rows = [{"Time": f"{item.start_time.strftime('%I:%M %p')} – {item.end_time.strftime('%I:%M %p')}", "Task": item.task_title, "Duration": minutes_label(item.duration_minutes), "Priority": f"{item.priority_level.title()} ({item.priority_score}/20)"} for item in schedule["schedule"]]
        st.dataframe(rows, hide_index=True, width="stretch", alt="A priority-ordered focus plan showing each scheduled task and time slot.")
    if schedule["unscheduled"]:
        st.warning("These tasks need another time block", title="Not enough time in this plan")
        st.write(", ".join(task.title for task in schedule["unscheduled"]))


def render_breakdown(agent: ProductivityAgent) -> None:
    st.title("Break down a goal")
    st.write("Turn a large outcome into small, schedulable next steps.")
    parents = [task for task in agent.list_tasks("pending") if task.parent_task_id is None]
    if not parents:
        st.info("Create an open task first, then return here to add its next steps.", icon=":material/account_tree:")
        return
    options = {f"{task.title} · {minutes_label(task.estimated_minutes)}": task.id for task in parents}
    selected_label = st.selectbox("Goal or parent task", list(options))
    parent_id = options[selected_label]
    with st.form("add_subtask", clear_on_submit=True):
        subtask_title = st.text_input("Next step", placeholder="For example: Draft the outline")
        col_one, col_two, col_three = st.columns(3)
        duration = col_one.number_input("Time needed (minutes)", min_value=5, max_value=480, value=30, step=5)
        impact = col_two.select_slider("Impact", options=[1, 2, 3, 4, 5], value=3)
        urgency = col_three.select_slider("Urgency", options=[1, 2, 3, 4, 5], value=3)
        add_step = st.form_submit_button("Add next step", icon=":material/add_task:", type="primary")
    if add_step:
        try:
            agent.add_subtask(parent_id, title=subtask_title, estimated_minutes=int(duration), importance=impact, urgency=urgency)
        except ValueError as error:
            st.error(str(error), title="Next step could not be added")
        else:
            st.success("Next step added.")
            st.rerun()
    breakdown = agent.get_task_breakdown(parent_id)
    st.divider()
    st.subheader("Progress")
    progress = breakdown["progress"]
    st.progress(progress["percentage"] / 100, text=f"{progress['completed']} of {progress['total']} steps complete")
    subtasks = breakdown["subtasks"]
    if not subtasks:
        st.caption("No next steps yet. Add the smallest meaningful action above.")
    for task in subtasks:
        render_task_card(agent, task, priority_lookup(agent))


def render_insights(agent: ProductivityAgent) -> None:
    st.title("AI focus coach")
    st.write("Get a concise, read-only recommendation based on your current open tasks developed by @Rajarshi Yadav.")
    st.info("This uses your configured Ollama or Gemini provider. It will not create, edit, complete, or delete tasks.", icon=":material/privacy_tip:")
    if st.button("Generate focus insight", icon=":material/auto_awesome:", type="primary"):
        with st.spinner("Reviewing your workload…"):
            try:
                insight = agent.generate_productivity_insight()
            except Exception as error:
                st.error(f"The focus coach is unavailable: {error}", title="Could not generate insight")
            else:
                st.session_state["insight"] = insight
    if insight := st.session_state.get("insight"):
        with st.container(border=True):
            st.subheader("Recommendation")
            st.markdown(insight)


def main() -> None:
    agent = get_agent()
    with st.sidebar:
        st.title("FocusFlow")
        st.caption("Personal productivity agent developed by @Rajarshi-Yadav")
        st.divider()
        page = st.radio(
            "Workspace",
            ["Today", "Tasks", "Plan", "Break down", "AI coach"],
            format_func=lambda value: {
                "Today": "Today",
                "Tasks": "Tasks",
                "Plan": "Plan time",
                "Break down": "Break down a goal",
                "AI coach": "AI focus coach",
            }[value],
            key="page",
        )
        st.divider()
        summary = agent.get_dashboard_summary()
        st.caption(f"{summary['pending_tasks']} open · {summary['completed_tasks']} completed")

    if page == "Today":
        render_dashboard(agent)
    elif page == "Tasks":
        render_tasks(agent)
    elif page == "Plan":
        render_plan(agent)
    elif page == "Break down":
        render_breakdown(agent)
    else:
        render_insights(agent)


if __name__ == "__main__":
    main()
