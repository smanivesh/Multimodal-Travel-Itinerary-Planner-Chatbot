"""
Test script for State Store with JSON and SQLite backends.
"""

from memory import StateStore, StoredTask, StoredPlan
import os


def test_json_backend():
    """Test JSON backend."""
    print("=" * 60)
    print("TESTING JSON BACKEND")
    print("=" * 60)
    print()
    
    # Create state store with JSON backend
    store = StateStore(backend="json", storage_path="test_state.json")
    
    # Create a test plan
    plan_id = "test_plan_001"
    store.save_execution_report(
        plan_id=plan_id,
        goal="Test plan for state store",
        total_tasks=3,
        completed_tasks=2,
        failed_tasks=0,
        skipped_tasks=1,
        success=True,
        total_execution_time=45.5
    )
    print(f"✓ Saved plan: {plan_id}")
    
    # Save task statuses
    tasks = [
        {
            "task_id": "task_1",
            "description": "Create a file",
            "status": "completed",
            "output": "File created successfully",
            "execution_time": 2.5,
            "result": "success"
        },
        {
            "task_id": "task_2",
            "description": "Write content to file",
            "status": "completed",
            "output": "Content written successfully",
            "execution_time": 1.2,
            "result": "success"
        },
        {
            "task_id": "task_3",
            "description": "Read file",
            "status": "skipped",
            "output": None,
            "execution_time": None,
            "result": "skipped"
        }
    ]
    
    for task_data in tasks:
        store.save_task_status(
            plan_id=plan_id,
            **task_data
        )
        print(f"✓ Saved task: {task_data['task_id']}")
    
    print()
    print("-" * 60)
    print("RETRIEVING DATA")
    print("-" * 60)
    print()
    
    # Retrieve plan
    plan = store.get_execution_report(plan_id)
    if plan:
        print(f"Plan ID: {plan.plan_id}")
        print(f"Goal: {plan.goal}")
        print(f"Total Tasks: {plan.total_tasks}")
        print(f"Completed: {plan.completed_tasks}")
        print(f"Failed: {plan.failed_tasks}")
        print(f"Skipped: {plan.skipped_tasks}")
        print(f"Success: {plan.success}")
        print()
    
    # Retrieve all tasks
    all_tasks = store.get_all_tasks(plan_id)
    print(f"Tasks for plan {plan_id}:")
    for task in all_tasks:
        print(f"  - {task.task_id}: {task.status}")
        if task.output:
            print(f"    Output: {task.output[:50]}...")
    
    print()
    
    # Clean up
    os.remove("test_state.json")
    print("✓ Cleaned up test file")


def test_sqlite_backend():
    """Test SQLite backend."""
    print("=" * 60)
    print("TESTING SQLITE BACKEND")
    print("=" * 60)
    print()
    
    # Create state store with SQLite backend
    store = StateStore(backend="sqlite", storage_path="test_state.db")
    
    # Create a test plan
    plan_id = "test_plan_002"
    store.save_execution_report(
        plan_id=plan_id,
        goal="Test plan with SQLite backend",
        total_tasks=2,
        completed_tasks=2,
        failed_tasks=0,
        skipped_tasks=0,
        success=True,
        total_execution_time=30.0
    )
    print(f"✓ Saved plan: {plan_id}")
    
    # Save task statuses
    store.save_task_status(
        plan_id=plan_id,
        task_id="task_1",
        description="Execute API call",
        status="completed",
        output="API call successful",
        execution_time=5.0,
        result="success"
    )
    print(f"✓ Saved task: task_1")
    
    store.save_task_status(
        plan_id=plan_id,
        task_id="task_2",
        description="Process response",
        status="completed",
        output="Response processed successfully",
        execution_time=3.0,
        result="success",
        metadata={"status_code": 200, "response_size": 1024}
    )
    print(f"✓ Saved task: task_2")
    
    print()
    print("-" * 60)
    print("RETRIEVING DATA")
    print("-" * 60)
    print()
    
    # Retrieve plan
    plan = store.get_execution_report(plan_id)
    if plan:
        print(f"Plan ID: {plan.plan_id}")
        print(f"Goal: {plan.goal}")
        print(f"Total Tasks: {plan.total_tasks}")
        print(f"Completed: {plan.completed_tasks}")
        print()
    
    # Retrieve specific task
    task = store.get_task_status(plan_id, "task_1")
    if task:
        print(f"Task {task.task_id}:")
        print(f"  Status: {task.status}")
        print(f"  Output: {task.output}")
        print(f"  Execution Time: {task.execution_time}s")
        print()
    
    # List all plans
    all_plans = store.list_all_plans()
    print(f"Total plans in storage: {len(all_plans)}")
    for p in all_plans:
        print(f"  - {p.plan_id}: {p.goal}")
    
    print()
    
    # Clean up
    os.remove("test_state.db")
    print("✓ Cleaned up test file")


def main():
    """Run all tests."""
    print("\n")
    test_json_backend()
    print("\n")
    test_sqlite_backend()
    print("\n")
    print("=" * 60)
    print("ALL TESTS COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
