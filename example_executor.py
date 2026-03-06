"""
Example usage of the Executor Agent.

This script demonstrates how to use the ExecutorAgent to execute
tasks from a plan.
"""

from planner import PlannerAgent, Plan, Task, TaskStatus
from executor import ExecutorAgent, ExecutionResult
from tools import ToolRegistry


def create_example_plan() -> Plan:
    """Create an example plan for demonstration."""
    from planner import Task, TaskStatus
    
    tasks = [
        Task(
            id="task_1",
            description="Create a new file called hello.txt",
            dependencies=[],
            priority=8,
            estimated_time="2 minutes"
        ),
        Task(
            id="task_2",
            description="Write 'Hello World' to the file",
            dependencies=["task_1"],
            priority=7,
            estimated_time="1 minute"
        ),
        Task(
            id="task_3",
            description="Read the file contents",
            dependencies=["task_2"],
            priority=6,
            estimated_time="1 minute"
        ),
        Task(
            id="task_4",
            description="Execute a Python script to test the code",
            dependencies=["task_3"],
            priority=5,
            estimated_time="5 minutes"
        )
    ]
    
    return Plan(
        goal="Create and test a hello world file",
        tasks=tasks
    )


def main():
    """Example usage of the Executor Agent."""
    
    print("=" * 60)
    print("EXECUTOR AGENT DEMO")
    print("=" * 60)
    print()
    
    # Create an example plan
    print("Creating example plan...")
    plan = create_example_plan()
    
    print(f"Goal: {plan.goal}")
    print(f"Number of tasks: {len(plan.tasks)}")
    print()
    
    # Initialize executor agent
    print("Initializing Executor Agent...")
    executor = ExecutorAgent(
        tool_registry=ToolRegistry(),
        max_retries=2,
        continue_on_error=True,
        dry_run=True  # Set to False to actually execute
    )
    
    print(f"Available tools: {[t['name'] for t in executor.tool_registry.list_tools()]}")
    print()
    
    # Execute the plan
    print("Executing plan...")
    print("-" * 60)
    report = executor.execute_plan(plan)
    
    # Display results
    print("\n" + "=" * 60)
    print("EXECUTION RESULTS")
    print("=" * 60)
    print()
    
    summary = executor.get_execution_summary(report)
    print(summary)
    
    # Display JSON output
    print("\n" + "=" * 60)
    print("JSON OUTPUT")
    print("=" * 60)
    print(report.to_json(indent=2))
    
    # Show task statuses
    print("\n" + "=" * 60)
    print("TASK STATUSES")
    print("=" * 60)
    for task in plan.tasks:
        print(f"{task.id}: {task.status.value}")


if __name__ == "__main__":
    main()
