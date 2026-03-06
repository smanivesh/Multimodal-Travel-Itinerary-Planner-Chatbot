"""
Tool Registry - Manages and provides access to execution tools with schemas.

This module provides a registry system for tools with input schemas,
callable functions, and proper validation.
"""

import json
import os
import subprocess
import re
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from abc import ABC, abstractmethod


@dataclass
class ToolSchema:
    """Input schema for a tool using JSON Schema format."""
    type: str = "object"
    properties: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    required: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert schema to dictionary."""
        return {
            "type": self.type,
            "properties": self.properties,
            "required": self.required
        }


class Tool:
    """
    Represents a tool with name, description, callable function, and input schema.
    
    Tools can be called with validated inputs based on their schema.
    """
    
    def __init__(
        self,
        name: str,
        description: str,
        callable_func: Callable[[Dict[str, Any]], Dict[str, Any]],
        input_schema: ToolSchema,
        task_keywords: Optional[List[str]] = None
    ):
        """
        Initialize a tool.
        
        Args:
            name: Unique name of the tool
            description: Description of what the tool does
            callable_func: Callable function that executes the tool
            input_schema: Input schema for validating tool inputs
            task_keywords: Keywords that match this tool (for auto-selection)
        """
        self.name = name
        self.description = description
        self.callable_func = callable_func
        self.input_schema = input_schema
        self.task_keywords = task_keywords or []
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the tool with validated inputs.
        
        Args:
            inputs: Input parameters for the tool
            
        Returns:
            Dictionary with execution results:
            - 'success': bool
            - 'output': str (result or error message)
            - 'metadata': dict (optional additional info)
        """
        # Validate inputs against schema
        validation_error = self._validate_inputs(inputs)
        if validation_error:
            return {
                'success': False,
                'output': f"Input validation failed: {validation_error}",
                'metadata': {'schema': self.input_schema.to_dict()}
            }
        
        try:
            # Execute the callable function
            result = self.callable_func(inputs)
            return result
        except Exception as e:
            return {
                'success': False,
                'output': f"Tool execution failed: {str(e)}",
                'metadata': {'error_type': type(e).__name__}
            }
    
    def _validate_inputs(self, inputs: Dict[str, Any]) -> Optional[str]:
        """
        Validate inputs against the schema.
        
        Args:
            inputs: Inputs to validate
            
        Returns:
            Error message if validation fails, None otherwise
        """
        # Check required fields
        for required_field in self.input_schema.required:
            if required_field not in inputs:
                return f"Missing required field: {required_field}"
        
        # Check field types
        for field_name, field_schema in self.input_schema.properties.items():
            if field_name in inputs:
                expected_type = field_schema.get('type')
                if expected_type:
                    actual_value = inputs[field_name]
                    type_mapping = {
                        'string': str,
                        'integer': int,
                        'number': (int, float),
                        'boolean': bool,
                        'object': dict,
                        'array': list
                    }
                    expected_python_type = type_mapping.get(expected_type)
                    if expected_python_type and not isinstance(actual_value, expected_python_type):
                        return f"Field '{field_name}' should be of type {expected_type}, got {type(actual_value).__name__}"
        
        return None
    
    def matches(self, task_description: str) -> bool:
        """
        Check if this tool matches the given task description.
        
        Args:
            task_description: The task description to match
            
        Returns:
            True if this tool should handle the task
        """
        if not self.task_keywords:
            return False
        description_lower = task_description.lower()
        return any(keyword.lower() in description_lower for keyword in self.task_keywords)
    
    def get_schema_dict(self) -> Dict[str, Any]:
        """Get the input schema as a dictionary."""
        return self.input_schema.to_dict()


# Tool Implementation Functions

def file_read_func(inputs: Dict[str, Any]) -> Dict[str, Any]:
    """Read a file."""
    file_path = inputs.get('file_path', '')
    encoding = inputs.get('encoding', 'utf-8')
    
    try:
        if not os.path.exists(file_path):
            return {
                'success': False,
                'output': f"File not found: {file_path}",
                'metadata': {}
            }
        
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read()
        
        return {
            'success': True,
            'output': content,
            'metadata': {
                'file_path': file_path,
                'file_size': len(content),
                'encoding': encoding
            }
        }
    except Exception as e:
        return {
            'success': False,
            'output': f"Failed to read file: {str(e)}",
            'metadata': {'error_type': type(e).__name__}
        }


def file_write_func(inputs: Dict[str, Any]) -> Dict[str, Any]:
    """Write content to a file."""
    file_path = inputs.get('file_path', '')
    content = inputs.get('content', '')
    mode = inputs.get('mode', 'w')  # 'w' for write, 'a' for append
    encoding = inputs.get('encoding', 'utf-8')
    
    try:
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) else '.', exist_ok=True)
        
        with open(file_path, mode, encoding=encoding) as f:
            f.write(content)
        
        return {
            'success': True,
            'output': f"Successfully wrote {len(content)} characters to {file_path}",
            'metadata': {
                'file_path': file_path,
                'content_length': len(content),
                'mode': mode,
                'encoding': encoding
            }
        }
    except Exception as e:
        return {
            'success': False,
            'output': f"Failed to write file: {str(e)}",
            'metadata': {'error_type': type(e).__name__}
        }


def api_call_func(inputs: Dict[str, Any]) -> Dict[str, Any]:
    """Make an API call (HTTP request)."""
    url = inputs.get('url', '')
    method = inputs.get('method', 'GET').upper()
    headers = inputs.get('headers', {})
    data = inputs.get('data', None)
    params = inputs.get('params', {})
    
    try:
        import urllib.request
        import urllib.parse
        import urllib.error
        
        # Build URL with parameters
        if params:
            url += '?' + urllib.parse.urlencode(params)
        
        # Prepare request
        req = urllib.request.Request(url, headers=headers)
        req.get_method = lambda: method
        
        # Add data for POST/PUT requests
        if data and method in ['POST', 'PUT', 'PATCH']:
            if isinstance(data, dict):
                data_bytes = urllib.parse.urlencode(data).encode('utf-8')
            else:
                data_bytes = str(data).encode('utf-8')
        else:
            data_bytes = None
        
        # Make the request
        with urllib.request.urlopen(req, data=data_bytes, timeout=10) as response:
            response_data = response.read().decode('utf-8')
            status_code = response.getcode()
            
            # Try to parse JSON response
            try:
                response_json = json.loads(response_data)
                output = json.dumps(response_json, indent=2)
            except json.JSONDecodeError:
                output = response_data
        
        return {
            'success': True,
            'output': output,
            'metadata': {
                'url': url,
                'method': method,
                'status_code': status_code,
                'response_length': len(output)
            }
        }
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8') if hasattr(e, 'read') else str(e)
        return {
            'success': False,
            'output': f"HTTP Error {e.code}: {error_body}",
            'metadata': {'status_code': e.code, 'url': url}
        }
    except urllib.error.URLError as e:
        return {
            'success': False,
            'output': f"URL Error: {str(e)}",
            'metadata': {'url': url}
        }
    except Exception as e:
        return {
            'success': False,
            'output': f"API call failed: {str(e)}",
            'metadata': {'error_type': type(e).__name__}
        }


def system_command_func(inputs: Dict[str, Any]) -> Dict[str, Any]:
    """Execute a system command (can be mocked for safety)."""
    command = inputs.get('command', '')
    args = inputs.get('args', [])
    timeout = inputs.get('timeout', 30)
    mock = inputs.get('mock', False)  # Safety flag to mock execution
    
    try:
        # If mock is enabled, simulate command execution
        if mock:
            return {
                'success': True,
                'output': f"[MOCKED] Would execute: {command} {' '.join(str(a) for a in args)}",
                'metadata': {
                    'command': command,
                    'args': args,
                    'mocked': True
                }
            }
        
        # Build command list
        cmd_list = [command] + [str(arg) for arg in args] if args else command.split()
        
        # Execute command
        result = subprocess.run(
            cmd_list,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False
        )
        
        output = result.stdout
        error_output = result.stderr
        
        if result.returncode == 0:
            return {
                'success': True,
                'output': output or "Command executed successfully",
                'metadata': {
                    'command': ' '.join(cmd_list),
                    'return_code': result.returncode,
                    'stderr': error_output if error_output else None
                }
            }
        else:
            return {
                'success': False,
                'output': f"Command failed with return code {result.returncode}\n{error_output or output}",
                'metadata': {
                    'command': ' '.join(cmd_list),
                    'return_code': result.returncode,
                    'stderr': error_output
                }
            }
    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'output': f"Command timed out after {timeout} seconds",
            'metadata': {'command': command, 'timeout': timeout}
        }
    except FileNotFoundError:
        return {
            'success': False,
            'output': f"Command not found: {command}",
            'metadata': {'command': command}
        }
    except Exception as e:
        return {
            'success': False,
            'output': f"Command execution failed: {str(e)}",
            'metadata': {'error_type': type(e).__name__}
        }


class ToolRegistry:
    """
    Registry that manages tools with schemas and callable functions.
    """
    
    def __init__(self):
        """Initialize the tool registry with default tools."""
        self._tools: List[Tool] = []
        self._register_default_tools()
    
    def _register_default_tools(self):
        """Register default tools with their schemas."""
        
        # File Read Tool
        file_read_schema = ToolSchema(
            properties={
                'file_path': {
                    'type': 'string',
                    'description': 'Path to the file to read'
                },
                'encoding': {
                    'type': 'string',
                    'description': 'File encoding (default: utf-8)',
                    'default': 'utf-8'
                }
            },
            required=['file_path']
        )
        self.register(Tool(
            name="file_read",
            description="Read contents from a file",
            callable_func=file_read_func,
            input_schema=file_read_schema,
            task_keywords=["read", "file", "load", "open"]
        ))
        
        # File Write Tool
        file_write_schema = ToolSchema(
            properties={
                'file_path': {
                    'type': 'string',
                    'description': 'Path to the file to write'
                },
                'content': {
                    'type': 'string',
                    'description': 'Content to write to the file'
                },
                'mode': {
                    'type': 'string',
                    'description': 'Write mode: "w" for write, "a" for append (default: w)',
                    'default': 'w'
                },
                'encoding': {
                    'type': 'string',
                    'description': 'File encoding (default: utf-8)',
                    'default': 'utf-8'
                }
            },
            required=['file_path', 'content']
        )
        self.register(Tool(
            name="file_write",
            description="Write content to a file",
            callable_func=file_write_func,
            input_schema=file_write_schema,
            task_keywords=["write", "file", "create", "save", "store"]
        ))
        
        # API Call Tool
        api_call_schema = ToolSchema(
            properties={
                'url': {
                    'type': 'string',
                    'description': 'URL to make the request to'
                },
                'method': {
                    'type': 'string',
                    'description': 'HTTP method (GET, POST, PUT, DELETE, etc.)',
                    'default': 'GET'
                },
                'headers': {
                    'type': 'object',
                    'description': 'HTTP headers as key-value pairs'
                },
                'data': {
                    'type': 'object',
                    'description': 'Request body data (for POST/PUT requests)'
                },
                'params': {
                    'type': 'object',
                    'description': 'URL query parameters'
                }
            },
            required=['url']
        )
        self.register(Tool(
            name="api_call",
            description="Make an HTTP API request",
            callable_func=api_call_func,
            input_schema=api_call_schema,
            task_keywords=["api", "http", "request", "fetch", "call", "url", "web"]
        ))
        
        # System Command Tool
        system_command_schema = ToolSchema(
            properties={
                'command': {
                    'type': 'string',
                    'description': 'Command to execute'
                },
                'args': {
                    'type': 'array',
                    'description': 'Command arguments as array',
                    'items': {'type': 'string'}
                },
                'timeout': {
                    'type': 'integer',
                    'description': 'Timeout in seconds (default: 30)',
                    'default': 30
                },
                'mock': {
                    'type': 'boolean',
                    'description': 'If true, mock the command instead of executing (default: True for safety)',
                    'default': True
                }
            },
            required=['command']
        )
        self.register(Tool(
            name="system_command",
            description="Execute a system command (mocked by default for safety)",
            callable_func=system_command_func,
            input_schema=system_command_schema,
            task_keywords=["command", "execute", "run", "shell", "system", "cmd"]
        ))
    
    def register(self, tool: Tool):
        """
        Register a new tool.
        
        Args:
            tool: The tool to register
        """
        # Remove existing tool with same name if exists
        self._tools = [t for t in self._tools if t.name != tool.name]
        self._tools.append(tool)
    
    def get_tool(self, name: str) -> Optional[Tool]:
        """
        Get a tool by name.
        
        Args:
            name: Name of the tool
            
        Returns:
            The tool if found, None otherwise
        """
        for tool in self._tools:
            if tool.name == name:
                return tool
        return None
    
    def get_tool_by_task(self, task_description: str) -> Optional[Tool]:
        """
        Get the most appropriate tool for a task description.
        
        Args:
            task_description: Description of the task
            
        Returns:
            The tool that matches the task, or None if no tool matches
        """
        for tool in self._tools:
            if tool.matches(task_description):
                return tool
        return None
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """
        List all registered tools with their schemas.
        
        Returns:
            List of tool information dictionaries
        """
        return [
            {
                'name': tool.name,
                'description': tool.description,
                'schema': tool.get_schema_dict(),
                'task_keywords': tool.task_keywords
            }
            for tool in self._tools
        ]
    
    def get_tool_names(self) -> List[str]:
        """Get list of all registered tool names."""
        return [tool.name for tool in self._tools]
