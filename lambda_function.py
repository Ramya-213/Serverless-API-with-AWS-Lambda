"""
PROJECT 3: Serverless API with AWS Lambda
CodTech Cloud Computing Internship

A fully serverless REST API for a Todo/Task Manager.

AWS Services:
  - AWS Lambda (Python 3.11) - Business logic
  - Amazon API Gateway - HTTP endpoints
  - Amazon DynamoDB - NoSQL database
  - IAM Role - Permissions

API Endpoints:
  GET    /todos         - List all todos
  POST   /todos         - Create a todo
  GET    /todos/{id}    - Get one todo
  PUT    /todos/{id}    - Update a todo
  DELETE /todos/{id}    - Delete a todo
"""

import json
import boto3
import uuid
import logging
from datetime import datetime, timezone
from boto3.dynamodb.conditions import Key

# --- Setup ---
logger = logging.getLogger()
logger.setLevel(logging.INFO)

dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
TABLE_NAME = 'codtech-todos'  # Change to your DynamoDB table name
table = dynamodb.Table(TABLE_NAME)

# --- CORS Headers ---
CORS_HEADERS = {
    'Content-Type': 'application/json',
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type,Authorization'
}

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def response(status_code, body):
    """Build a standard HTTP response."""
    return {
        'statusCode': status_code,
        'headers': CORS_HEADERS,
        'body': json.dumps(body, default=str)
    }

def parse_body(event):
    """Safely parse JSON request body."""
    try:
        return json.loads(event.get('body') or '{}')
    except Exception:
        return {}

# ============================================================
# CRUD OPERATIONS
# ============================================================

def get_all_todos():
    """Retrieve all todos from DynamoDB."""
    try:
        result = table.scan()
        todos = result.get('Items', [])
        # Sort by createdAt descending
        todos.sort(key=lambda x: x.get('createdAt', ''), reverse=True)
        return response(200, {'todos': todos, 'count': len(todos)})
    except Exception as e:
        logger.error(f"Error getting todos: {e}")
        return response(500, {'error': str(e)})


def create_todo(body):
    """Create a new todo item in DynamoDB."""
    title = body.get('title', '').strip()
    if not title:
        return response(400, {'error': 'Title is required'})

    todo = {
        'id': str(uuid.uuid4()),       # Unique ID
        'title': title,
        'description': body.get('description', ''),
        'status': 'pending',            # pending | in-progress | done
        'priority': body.get('priority', 'medium'),  # low | medium | high
        'createdAt': datetime.now(timezone.utc).isoformat(),
        'updatedAt': datetime.now(timezone.utc).isoformat()
    }

    try:
        table.put_item(Item=todo)
        logger.info(f"Created todo: {todo['id']}")
        return response(201, {'message': 'Todo created', 'todo': todo})
    except Exception as e:
        logger.error(f"Error creating todo: {e}")
        return response(500, {'error': str(e)})


def get_todo_by_id(todo_id):
    """Get a single todo by ID."""
    try:
        result = table.get_item(Key={'id': todo_id})
        todo = result.get('Item')
        if not todo:
            return response(404, {'error': f'Todo {todo_id} not found'})
        return response(200, {'todo': todo})
    except Exception as e:
        logger.error(f"Error getting todo {todo_id}: {e}")
        return response(500, {'error': str(e)})


def update_todo(todo_id, body):
    """Update an existing todo."""
    # First check it exists
    existing = table.get_item(Key={'id': todo_id}).get('Item')
    if not existing:
        return response(404, {'error': f'Todo {todo_id} not found'})

    # Build update expression dynamically
    allowed_fields = ['title', 'description', 'status', 'priority']
    update_parts = ['updatedAt = :updatedAt']
    expr_values = {':updatedAt': datetime.now(timezone.utc).isoformat()}

    for field in allowed_fields:
        if field in body:
            update_parts.append(f'{field} = :{field}')
            expr_values[f':{field}'] = body[field]

    try:
        result = table.update_item(
            Key={'id': todo_id},
            UpdateExpression='SET ' + ', '.join(update_parts),
            ExpressionAttributeValues=expr_values,
            ReturnValues='ALL_NEW'
        )
        updated = result.get('Attributes', {})
        return response(200, {'message': 'Todo updated', 'todo': updated})
    except Exception as e:
        logger.error(f"Error updating todo {todo_id}: {e}")
        return response(500, {'error': str(e)})


def delete_todo(todo_id):
    """Delete a todo by ID."""
    existing = table.get_item(Key={'id': todo_id}).get('Item')
    if not existing:
        return response(404, {'error': f'Todo {todo_id} not found'})

    try:
        table.delete_item(Key={'id': todo_id})
        logger.info(f"Deleted todo: {todo_id}")
        return response(200, {'message': f'Todo {todo_id} deleted successfully'})
    except Exception as e:
        logger.error(f"Error deleting todo {todo_id}: {e}")
        return response(500, {'error': str(e)})


# ============================================================
# MAIN LAMBDA HANDLER
# ============================================================

def lambda_handler(event, context):
    """
    Routes incoming API Gateway requests to the correct CRUD function.
    """
    logger.info(f"Event: {json.dumps(event)}")

    method = event.get('httpMethod', '')
    path = event.get('path', '')
    path_params = event.get('pathParameters') or {}
    todo_id = path_params.get('id')

    # Handle CORS preflight
    if method == 'OPTIONS':
        return response(200, {})

    # Route to correct handler
    # GET /todos
    if method == 'GET' and path == '/todos':
        return get_all_todos()

    # POST /todos
    elif method == 'POST' and path == '/todos':
        body = parse_body(event)
        return create_todo(body)

    # GET /todos/{id}
    elif method == 'GET' and todo_id:
        return get_todo_by_id(todo_id)

    # PUT /todos/{id}
    elif method == 'PUT' and todo_id:
        body = parse_body(event)
        return update_todo(todo_id, body)

    # DELETE /todos/{id}
    elif method == 'DELETE' and todo_id:
        return delete_todo(todo_id)

    else:
        return response(404, {'error': 'Route not found', 'path': path, 'method': method})