# Project 3: Serverless API with AWS Lambda

## Intern Details
-Intern ID:CITS821
-Name:Thalatam Ramya Prasanna
-Internship duration:6 Weeks
-Domain:Cloud Computing

## CodTech Cloud Computing Internship

| Field | Details |
|-------|---------|
| **Project Name** | Serverless REST API – Todo Manager |
| **Project Scope** | Build a full CRUD REST API using AWS Lambda, API Gateway, and DynamoDB |
| **Tech Stack** | AWS Lambda (Python), API Gateway, DynamoDB, HTML/CSS/JS |

---

## 📌 Project Overview

A fully serverless REST API with no traditional servers. The backend scales automatically with demand and you only pay when the API is called.

**API Endpoints:**
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /todos | List all todos |
| POST | /todos | Create a new todo |
| GET | /todos/{id} | Get one todo |
| PUT | /todos/{id} | Update a todo |
| DELETE | /todos/{id} | Delete a todo |

---

## 🗂️ Folder Structure
```
project3-serverless-api/
├── lambda_function.py   # Lambda handler (all CRUD logic)
├── index.html           # API Tester frontend
├── style.css            # Styling
├── script.js            # Frontend API calls
└── README.md
```

---

## 🚀 Deployment Steps

### Step 1: Create DynamoDB Table
```
1. AWS Console → DynamoDB → Create Table
2. Table name: codtech-todos
3. Partition key: id (String)
4. Use default settings → Create
```

### Step 2: Create Lambda Function
```
1. Lambda → Create Function → Author from Scratch
2. Name: codtech-serverless-api
3. Runtime: Python 3.11
4. Copy lambda_function.py code
5. Add environment variable: TABLE_NAME = codtech-todos
```

### Step 3: Add IAM Permissions to Lambda
```
Go to Lambda → Configuration → Permissions → Execution Role
Attach policy: AmazonDynamoDBFullAccess
```

### Step 4: Create API Gateway
```
1. API Gateway → Create REST API
2. Create resources: /todos and /todos/{id}
3. Add methods: GET, POST (on /todos)
4. Add methods: GET, PUT, DELETE (on /todos/{id})
5. Integration: Lambda Proxy for all methods
6. Enable CORS on all resources
7. Deploy to stage: prod
```

### Step 5: Test API
```bash
# Get all todos
curl https://YOUR_URL/prod/todos

# Create todo
curl -X POST https://YOUR_URL/prod/todos \
  -H "Content-Type: application/json" \
  -d '{"title":"Learn AWS Lambda","priority":"high"}'

# Update todo
curl -X PUT https://YOUR_URL/prod/todos/UUID \
  -H "Content-Type: application/json" \
  -d '{"status":"done"}'

# Delete todo
curl -X DELETE https://YOUR_URL/prod/todos/UUID
```

---

## 💡 Key Concepts Learned
- AWS Lambda functions (serverless compute)
- Amazon DynamoDB (NoSQL database)
- API Gateway REST APIs with proxy integration
- Python boto3 DynamoDB operations
- CRUD operations in serverless architecture
- IAM roles and permissions