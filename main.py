"""
Main agent loop.

Takes a user goal, plans tasks, executes them, loops until completion,
and returns a final structured JSON result.
"""

import json
import os
import time
from typing import Any, Dict, Optional

from planner import PlannerAgent, Plan, TaskStatus
from executor import ExecutorAgent
from tools import ToolRegistry


def run_agent_loop(
    goal: str,
    *,
    max_tasks: int = 10,
    max_iterations: int = 5,
    dry_run: bool = True,
    model_name: str = "gpt-4o-mini",
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """
    End-to-end loop:
    - plan tasks from goal
    - execute tasks
    - repeat until all tasks are completed or no progress is possible
    """
    api_key = api_key or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Set it to use PlannerAgent, or pass api_key."
        )

    planner = PlannerAgent(
        model_name=model_name,
        api_key=api_key,
        max_tasks=max_tasks,
        temperature=0.7,
    )

    executor = ExecutorAgent(
        tool_registry=ToolRegistry(),
        max_retries=2,
        continue_on_error=True,
        dry_run=dry_run,
    )

    plan: Plan = planner.plan(goal)

    last_completed = -1
    last_failed = -1
    final_report = None

    for iteration in range(1, max_iterations + 1):
        report = executor.execute_plan(plan)
        final_report = report

        # Check completion
        all_done = all(t.status == TaskStatus.COMPLETED for t in plan.tasks)
        if all_done:
            break

        # No-progress guard (avoid infinite loop)
        if report.completed_tasks == last_completed and report.failed_tasks == last_failed:
            break

        last_completed = report.completed_tasks
        last_failed = report.failed_tasks

        # Optional small delay if you later add async/external tools
        time.sleep(0.0)

    result: Dict[str, Any] = {
        "goal": goal,
        "plan": plan.to_dict(),
        "final_task_statuses": {t.id: t.status.value for t in plan.tasks},
        "execution_report": final_report.to_dict() if final_report else None,
    }
    return result


def main():
    goal = os.getenv("GOAL") or input("Enter your goal: ").strip()
    dry_run_env = os.getenv("DRY_RUN", "true").lower() in ("1", "true", "yes", "y")

    output = run_agent_loop(goal, dry_run=dry_run_env)
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
