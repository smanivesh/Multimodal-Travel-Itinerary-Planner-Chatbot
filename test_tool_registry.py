"""
Test script for the new Tool Registry with schemas and callable functions.
"""

from tools import ToolRegistry, Tool, ToolSchema


def main():
    """Test the tool registry with schemas."""
    
    print("=" * 60)
    print("TOOL REGISTRY TEST")
    print("=" * 60)
    print()
    
    # Initialize registry
    registry = ToolRegistry()
    
    # List all tools
    print("Registered Tools:")
    print("-" * 60)
    for tool_info in registry.list_tools():
        print(f"\nTool: {tool_info['name']}")
        print(f"Description: {tool_info['description']}")
        print(f"Keywords: {tool_info['task_keywords']}")
        print(f"Schema: {json.dumps(tool_info['schema'], indent=2)}")
    
    print("\n" + "=" * 60)
    print("TESTING TOOLS")
    print("=" * 60)
    print()
    
    # Test File Read Tool
    print("1. Testing file_read tool...")
    file_read_tool = registry.get_tool("file_read")
    if file_read_tool:
        # Test with valid inputs
        result = file_read_tool.execute({
            'file_path': 'test_file.txt'
        })
        print(f"   Result: {result['success']}")
        print(f"   Output: {result['output'][:100]}..." if len(result['output']) > 100 else f"   Output: {result['output']}")
    else:
        print("   Tool not found!")
    
    # Test File Write Tool
    print("\n2. Testing file_write tool...")
    file_write_tool = registry.get_tool("file_write")
    if file_write_tool:
        result = file_write_tool.execute({
            'file_path': 'test_output.txt',
            'content': 'Hello, World!\nThis is a test file.'
        })
        print(f"   Result: {result['success']}")
        print(f"   Output: {result['output']}")
        
        # Now read it back
        if result['success']:
            read_result = file_read_tool.execute({
                'file_path': 'test_output.txt'
            })
            print(f"   Read back: {read_result['output']}")
    else:
        print("   Tool not found!")
    
    # Test API Call Tool
    print("\n3. Testing api_call tool...")
    api_tool = registry.get_tool("api_call")
    if api_tool:
        result = api_tool.execute({
            'url': 'https://jsonplaceholder.typicode.com/posts/1',
            'method': 'GET'
        })
        print(f"   Result: {result['success']}")
        if result['success']:
            print(f"   Status: {result['metadata'].get('status_code')}")
            print(f"   Output preview: {result['output'][:150]}...")
        else:
            print(f"   Error: {result['output']}")
    else:
        print("   Tool not found!")
    
    # Test System Command Tool (mocked)
    print("\n4. Testing system_command tool (mocked)...")
    cmd_tool = registry.get_tool("system_command")
    if cmd_tool:
        result = cmd_tool.execute({
            'command': 'ls',
            'args': ['-la'],
            'mock': True  # Safe mock mode
        })
        print(f"   Result: {result['success']}")
        print(f"   Output: {result['output']}")
    else:
        print("   Tool not found!")
    
    # Test Tool Selection by Task Description
    print("\n" + "=" * 60)
    print("TESTING TOOL SELECTION BY TASK DESCRIPTION")
    print("=" * 60)
    print()
    
    test_tasks = [
        "Read the file config.json",
        "Write 'Hello World' to output.txt",
        "Make an API call to https://api.example.com/users",
        "Run the command python script.py"
    ]
    
    for task in test_tasks:
        tool = registry.get_tool_by_task(task)
        if tool:
            print(f"Task: {task}")
            print(f"  Selected Tool: {tool.name}")
            print()
        else:
            print(f"Task: {task}")
            print(f"  No tool matched")
            print()
    
    print("=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    import json
    main()
