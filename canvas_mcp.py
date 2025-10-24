#!/usr/bin/env python3
"""
Standalone Canvas MCP client that works cross-platform.
Users only need: this script + Canvas URL + Canvas API token
"""
import json
import os
import sys
import urllib.request
import urllib.parse
import ssl

def validate_canvas_config(canvas_url, canvas_token):
    """Validate Canvas configuration before use."""
    if not canvas_url:
        raise Exception("CANVAS_API_URL not set. Please set the CANVAS_API_URL environment variable.")
    if not canvas_token:
        raise Exception("CANVAS_API_TOKEN not set. Please set the CANVAS_API_TOKEN environment variable.")
    
    # Check URL format
    if not canvas_url.startswith(("http://", "https://")):
        raise Exception("CANVAS_API_URL must start with http:// or https://")
    
    # Check token format (Canvas tokens are typically 64+ chars)
    if len(canvas_token) < 20:
        raise Exception("CANVAS_API_TOKEN looks invalid (too short). Canvas tokens are typically 64+ characters.")

def make_canvas_api_call(endpoint, canvas_url, canvas_token, per_page=100):
    """Make a direct call to Canvas API."""
    url = f"{canvas_url.rstrip('/')}/api/v1/{endpoint.lstrip('/')}"
    
    # Add pagination if not already present
    separator = "&" if "?" in url else "?"
    url += f"{separator}per_page={per_page}"
    
    headers = {
        'Authorization': f'Bearer {canvas_token}',
        'Content-Type': 'application/json'
    }
    
    try:
        ssl_context = ssl._create_unverified_context()
        all_results = []
        
        while url:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, context=ssl_context) as response:
                results = json.loads(response.read().decode('utf-8'))
                
                # Handle both single objects and arrays
                if isinstance(results, list):
                    all_results.extend(results)
                else:
                    # Single object response, return immediately
                    return results
                
                # Check for next page in Link header
                link_header = response.headers.get('Link', '')
                url = None
                if link_header:
                    for link in link_header.split(','):
                        if 'rel="next"' in link:
                            url = link.split(';')[0].strip('<> ')
                            break
        
        return all_results
    
    except urllib.error.HTTPError as e:
        if e.code == 401:
            raise Exception(f"Canvas API error: Unauthorized (401). Check your CANVAS_API_TOKEN.")
        elif e.code == 403:
            raise Exception(f"Canvas API error: Permission Denied (403). You may not have access to this endpoint (instructor-only?).")
        elif e.code == 404:
            raise Exception(f"Canvas API error: Not Found (404). The requested resource does not exist.")
        else:
            raise Exception(f"Canvas API error (HTTP {e.code}): {str(e)}")
    except Exception as e:
        raise Exception(f"Canvas API error: {str(e)}")

def handle_canvas_tool_call(tool_name, arguments, canvas_url, canvas_token):
    """Handle Canvas tool calls directly."""
    
    if tool_name == "get_courses":
        endpoint = "courses"
        if arguments.get("enrollment_type"):
            endpoint += f"?enrollment_type={arguments['enrollment_type']}"
        return make_canvas_api_call(endpoint, canvas_url, canvas_token)
    
    elif tool_name == "get_course":
        course_id = arguments["course_id"]
        return make_canvas_api_call(f"courses/{course_id}", canvas_url, canvas_token)
    
    elif tool_name == "get_assignments":
        course_id = arguments["course_id"]
        return make_canvas_api_call(f"courses/{course_id}/assignments", canvas_url, canvas_token)
    
    elif tool_name == "get_assignment":
        course_id = arguments["course_id"]
        assignment_id = arguments["assignment_id"]
        return make_canvas_api_call(f"courses/{course_id}/assignments/{assignment_id}", canvas_url, canvas_token)
    
    elif tool_name == "get_users":
        course_id = arguments["course_id"]
        return make_canvas_api_call(f"courses/{course_id}/users", canvas_url, canvas_token)
    
    elif tool_name == "get_user":
        user_id = arguments["user_id"]
        return make_canvas_api_call(f"users/{user_id}", canvas_url, canvas_token)
    
    elif tool_name == "get_enrollments":
        course_id = arguments["course_id"]
        return make_canvas_api_call(f"courses/{course_id}/enrollments", canvas_url, canvas_token)
    
    elif tool_name == "get_modules":
        course_id = arguments["course_id"]
        return make_canvas_api_call(f"courses/{course_id}/modules", canvas_url, canvas_token)
    
    elif tool_name == "get_module_items":
        course_id = arguments["course_id"]
        module_id = arguments["module_id"]
        return make_canvas_api_call(f"courses/{course_id}/modules/{module_id}/items", canvas_url, canvas_token)
    
    elif tool_name == "get_pages":
        course_id = arguments["course_id"]
        sort = arguments.get("sort", "title")
        order = arguments.get("order", "asc")
        endpoint = f"courses/{course_id}/pages?sort={sort}&order={order}"
        return make_canvas_api_call(endpoint, canvas_url, canvas_token)
    
    elif tool_name == "get_page":
        course_id = arguments["course_id"]
        page_url = arguments["page_url"]
        return make_canvas_api_call(f"courses/{course_id}/pages/{page_url}", canvas_url, canvas_token)
    
    elif tool_name == "get_announcements":
        course_id = arguments["course_id"]
        return make_canvas_api_call(f"courses/{course_id}/discussion_topics?only_announcements=true", canvas_url, canvas_token)
    
    elif tool_name == "get_gradebook":
        course_id = arguments["course_id"]
        return make_canvas_api_call(f"courses/{course_id}/gradebook_history/feed", canvas_url, canvas_token)
    
    elif tool_name == "get_submissions":
        course_id = arguments["course_id"]
        assignment_id = arguments["assignment_id"]
        return make_canvas_api_call(f"courses/{course_id}/assignments/{assignment_id}/submissions", canvas_url, canvas_token)
    
    elif tool_name == "get_quizzes":
        course_id = arguments["course_id"]
        return make_canvas_api_call(f"courses/{course_id}/quizzes", canvas_url, canvas_token)
    
    elif tool_name == "get_quiz":
        course_id = arguments["course_id"]
        quiz_id = arguments["quiz_id"]
        return make_canvas_api_call(f"courses/{course_id}/quizzes/{quiz_id}", canvas_url, canvas_token)
    
    elif tool_name == "get_files":
        # Option A: Get files from a specific folder
        if "folder_id" in arguments:
            folder_id = arguments["folder_id"]
            return make_canvas_api_call(f"folders/{folder_id}/files", canvas_url, canvas_token)
        
        # Option B: Get all files in course (via folders)
        elif "course_id" in arguments:
            course_id = arguments["course_id"]
            # First get all folders, then aggregate their files
            folders = make_canvas_api_call(f"courses/{course_id}/folders", canvas_url, canvas_token)
            all_files = []
            for folder in folders:
                try:
                    files = make_canvas_api_call(f"folders/{folder['id']}/files", canvas_url, canvas_token)
                    all_files.extend(files)
                except Exception as e:
                    # Skip folders we can't access and continue
                    pass
            return all_files
        else:
            raise Exception("get_files requires either 'course_id' or 'folder_id'")
    
    elif tool_name == "get_folders":
        course_id = arguments["course_id"]
        return make_canvas_api_call(f"courses/{course_id}/folders", canvas_url, canvas_token)
    
    else:
        raise Exception(f"Unknown tool: {tool_name}")

def handle_mcp_request():
    """Handle MCP protocol requests from Claude Desktop."""
    try:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
                
            request = json.loads(line)
            method = request.get("method")
            request_id = request.get("id")
            
            if method == "initialize":
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "protocolVersion": "2025-06-18",
                        "capabilities": {
                            "tools": {},
                            "prompts": {},
                            "resources": {}
                        },
                        "serverInfo": {
                            "name": "canvas-mcp-standalone",
                            "version": "2.0.0"
                        }
                    }
                }
                
            elif method == "notifications/initialized":
                # No response needed for notifications
                continue
                
            elif method == "tools/list":
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "tools": [
                            {"name": "get_courses", "description": "Get your Canvas courses", "inputSchema": {"type": "object", "properties": {"enrollment_type": {"type": "string", "enum": ["student", "teacher", "ta", "observer"]}}}},
                            {"name": "get_course", "description": "Get course details", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}}, "required": ["course_id"]}},
                            {"name": "get_assignments", "description": "Get course assignments", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}}, "required": ["course_id"]}},
                            {"name": "get_assignment", "description": "Get assignment details", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}, "assignment_id": {"type": "integer"}}, "required": ["course_id", "assignment_id"]}},
                            {"name": "get_users", "description": "Get course users", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}}, "required": ["course_id"]}},
                            {"name": "get_user", "description": "Get user details", "inputSchema": {"type": "object", "properties": {"user_id": {"type": "integer"}}, "required": ["user_id"]}},
                            {"name": "get_enrollments", "description": "Get course enrollments", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}}, "required": ["course_id"]}},
                            {"name": "get_modules", "description": "Get course modules", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}}, "required": ["course_id"]}},
                            {"name": "get_module_items", "description": "Get module items", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}, "module_id": {"type": "integer"}}, "required": ["course_id", "module_id"]}},
                            {"name": "get_pages", "description": "Get course pages with sorting", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}, "sort": {"type": "string", "enum": ["title", "created_at", "updated_at"], "description": "Sort field (default: title)"}, "order": {"type": "string", "enum": ["asc", "desc"], "description": "Sort order (default: asc)"}}, "required": ["course_id"]}},
                            {"name": "get_page", "description": "Get page content", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}, "page_url": {"type": "string"}}, "required": ["course_id", "page_url"]}},
                            {"name": "get_announcements", "description": "Get course announcements", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}}, "required": ["course_id"]}},
                            {"name": "get_gradebook", "description": "Get gradebook data (Instructor only - requires view_all_grades permission)", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}}, "required": ["course_id"]}},
                            {"name": "get_submissions", "description": "Get assignment submissions (Instructor only - requires manage_grades permission)", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}, "assignment_id": {"type": "integer"}}, "required": ["course_id", "assignment_id"]}},
                            {"name": "get_quizzes", "description": "Get course quizzes", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}}, "required": ["course_id"]}},
                            {"name": "get_quiz", "description": "Get quiz details", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}, "quiz_id": {"type": "integer"}}, "required": ["course_id", "quiz_id"]}},
                            {"name": "get_files", "description": "Get files from folder or course (aggregated from all folders)", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}, "folder_id": {"type": "integer"}}, "oneOf": [{"required": ["course_id"]}, {"required": ["folder_id"]}]}},
                            {"name": "get_folders", "description": "Get course folders", "inputSchema": {"type": "object", "properties": {"course_id": {"type": "integer"}}, "required": ["course_id"]}}
                        ]
                    }
                }
                
            elif method == "prompts/list":
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "prompts": []
                    }
                }
                
            elif method == "resources/list":
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "resources": []
                    }
                }
                
            elif method == "tools/call":
                canvas_url = os.getenv("CANVAS_API_URL")
                canvas_token = os.getenv("CANVAS_API_TOKEN")
                
                # Validate configuration on first tool call
                try:
                    validate_canvas_config(canvas_url, canvas_token)
                except Exception as e:
                    response = {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "error": {"code": -1, "message": str(e)}
                    }
                    print(json.dumps(response), flush=True)
                    continue
                
                try:
                    tool_name = request["params"]["name"]
                    arguments = request["params"].get("arguments", {})
                    
                    result = handle_canvas_tool_call(tool_name, arguments, canvas_url, canvas_token)
                    
                    response = {
                        "jsonrpc": "2.0", 
                        "id": request_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": json.dumps(result, indent=2)
                                }
                            ]
                        }
                    }
                except Exception as e:
                    response = {
                        "jsonrpc": "2.0",
                        "id": request_id, 
                        "error": {"code": -1, "message": str(e)}
                    }
            else:
                response = {
                    "jsonrpc": "2.0", 
                    "id": request_id, 
                    "error": {"code": -1, "message": f"Unknown method: {method}"}
                }
            
            print(json.dumps(response), flush=True)
            
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)

if __name__ == "__main__":
    handle_mcp_request()