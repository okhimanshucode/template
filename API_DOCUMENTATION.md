# 📚 API Documentation

This document provides comprehensive documentation for all API endpoints in the Quantanite WFM Tool.

## 📋 Table of Contents

- [Authentication](#authentication)
- [Base URL](#base-url)
- [Common Headers](#common-headers)
- [Error Handling](#error-handling)
- [Service Endpoints](#service-endpoints)
- [Data Models](#data-models)
- [Examples](#examples)

## 🔐 Authentication

The WFM API uses JWT (JSON Web Token) based authentication. Most endpoints require a valid JWT token in the Authorization header.

### Getting a Token

```bash
POST /api/v1/auth/login
```

**Request Body:**

```json
{
  "username": "employee@company.com",
  "password": "your_password"
}
```

**Response:**

```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "employee": {
    "id": "uuid-here",
    "name": "John Doe",
    "email": "john.doe@company.com",
    "roles": {
      "names": ["admin", "manager"],
      "ids": ["role-uuid-1", "role-uuid-2"]
    }
  }
}
```

### Using the Token

Include the token in the Authorization header for subsequent requests:

```bash
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

## 🌐 Base URL

```
Development: http://localhost:8000
Production: https://your-domain.com
```

## 📋 Common Headers

```bash
Content-Type: application/json
Authorization: Bearer <jwt-token>
Accept: application/json
```

## ❌ Error Handling

### Standard Error Response

```json
{
  "detail": "Error description",
  "message": "User-friendly error message",
  "type": "error_type"
}
```

### HTTP Status Codes

- **200**: Success
- **201**: Created
- **400**: Bad Request
- **401**: Unauthorized
- **403**: Forbidden
- **404**: Not Found
- **422**: Validation Error
- **500**: Internal Server Error

## 🚀 Service Endpoints

### 1. Authentication Service (`/api/v1/auth`)

#### Login

```http
POST /api/v1/auth/login
```

**Description**: Authenticate employee and receive JWT token

**Request Body:**

```json
{
  "username": "employee@company.com",
  "password": "password123"
}
```

**Response:**

```json
{
  "access_token": "jwt-token-here",
  "token_type": "bearer",
  "expires_in": 86400,
  "employee": {
    "id": "uuid",
    "name": "John Doe",
    "email": "john@company.com",
    "roles": {
      "names": ["admin"],
      "ids": ["role-uuid"]
    }
  }
}
```

#### Logout

```http
POST /api/v1/auth/logout
```

**Description**: Logout employee and invalidate session

**Headers**: `Authorization: Bearer <token>`

**Response:**

```json
{
  "message": "Successfully logged out",
  "employee_id": "uuid"
}
```

#### Get Current Employee

```http
GET /api/v1/auth/me
```

**Description**: Get current authenticated employee information

**Headers**: `Authorization: Bearer <token>`

**Response:**

```json
{
  "id": "uuid",
  "name": "John Doe",
  "email": "john@company.com",
  "role": "admin",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### Refresh Token

```http
POST /api/v1/auth/refresh
```

**Description**: Refresh expired access token

**Headers**: `Authorization: Bearer <token>`

**Response:**

```json
{
  "access_token": "new-jwt-token",
  "token_type": "bearer",
  "expires_in": 86400
}
```

### 2. Employee Management Service (`/api/v1`)

#### Get All Employees

```http
GET /api/v1/get-all-employees
```

**Description**: Retrieve all employees with their roles and campaigns

**Response:**

```json
{
  "status": "Success",
  "code": 200,
  "data": [
    {
      "id": "uuid",
      "name": "John Doe",
      "email_address": "john@company.com",
      "designation": "Software Engineer",
      "location": "New York",
      "role_names": "admin, manager",
      "role_ids": ["role-uuid-1", "role-uuid-2"],
      "campaigns": [
        {
          "campaign_id": "campaign-uuid",
          "campaign_name": "Project Alpha",
          "client_name": "Client Corp"
        }
      ]
    }
  ]
}
```

#### Get Employee by ID

```http
GET /api/v1/get-employee-by-id/{employee_id}
```

**Description**: Retrieve specific employee by ID

**Path Parameters:**

- `employee_id`: Employee UUID

**Response:**

```json
{
  "status": "Success",
  "code": 200,
  "data": [
    {
      "id": "uuid",
      "name": "John Doe",
      "email_address": "john@company.com",
      "designation": "Software Engineer",
      "location": "New York"
    }
  ]
}
```

#### Create New Employee

```http
POST /api/v1/create-new-employees
```

**Description**: Create a new employee

**Headers**: `Authorization: Bearer <token>`

**Request Body:**

```json
{
  "name": "Jane Smith",
  "email_address": "jane@company.com",
  "designation": "Product Manager",
  "location": "San Francisco",
  "role_ids": ["role-uuid-1"],
  "campaign_ids": ["campaign-uuid-1"]
}
```

**Response:**

```json
{
  "status": "Success",
  "code": 200,
  "data": [
    {
      "id": "new-uuid",
      "name": "Jane Smith",
      "email_address": "jane@company.com",
      "designation": "Product Manager"
    }
  ]
}
```

#### Update Employee

```http
PUT /api/v1/update-employees/{employee_id}
```

**Description**: Update existing employee information

**Headers**: `Authorization: Bearer <token>`

**Path Parameters:**

- `employee_id`: Employee UUID

**Request Body:**

```json
{
  "designation": "Senior Product Manager",
  "location": "San Francisco"
}
```

**Response:**

```json
{
  "status": "Success",
  "code": 200,
  "data": [
    {
      "id": "uuid",
      "name": "Jane Smith",
      "designation": "Senior Product Manager",
      "location": "San Francisco"
    }
  ]
}
```

#### Delete Employee

```http
DELETE /api/v1/delete-employees/{employee_id}
```

**Description**: Delete employee and all related data

**Headers**: `Authorization: Bearer <token>`

**Path Parameters:**

- `employee_id`: Employee UUID

**Response:**

```json
{
  "status": "Success",
  "code": 200,
  "message": "Employee deleted successfully"
}
```

#### Bulk Create Employees

```http
POST /api/v1/create-new-employees-bulk
```

**Description**: Create multiple employees at once

**Headers**: `Authorization: Bearer <token>`

**Request Body:**

```json
{
  "employees": [
    {
      "name": "Employee 1",
      "email_address": "emp1@company.com",
      "designation": "Developer"
    },
    {
      "name": "Employee 2",
      "email_address": "emp2@company.com",
      "designation": "Designer"
    }
  ]
}
```

**Response:**

```json
{
  "status": "Success",
  "code": 200,
  "data": [
    {
      "id": "uuid-1",
      "name": "Employee 1",
      "email_address": "emp1@company.com"
    },
    {
      "id": "uuid-2",
      "name": "Employee 2",
      "email_address": "emp2@company.com"
    }
  ]
}
```

### 3. Password Management Endpoints

#### Forgot Password

```http
POST /api/v1/forgot-password
```

**Description**: Initiate password reset process

**Request Body:**

```json
{
  "email_address": "employee@company.com"
}
```

**Response:**

```json
{
  "status": "success",
  "code": 200,
  "message": "New password has been sent to your email address",
  "data": {
    "email": "employee@company.com"
  }
}
```

#### Reset Password

```http
POST /api/v1/reset-password
```

**Description**: Reset password using OTP

**Request Body:**

```json
{
  "email_address": "employee@company.com",
  "otp": "12345678",
  "new_password": "NewSecurePassword123!"
}
```

**Response:**

```json
{
  "status": "success",
  "code": 200,
  "message": "Password has been reset successfully"
}
```

#### Change Password

```http
POST /api/v1/change-password
```

**Description**: Change password for authenticated user

**Headers**: `Authorization: Bearer <token>`

**Request Body:**

```json
{
  "current_password": "OldPassword123!",
  "new_password": "NewSecurePassword456!",
  "confirm_password": "NewSecurePassword456!"
}
```

**Response:**

```json
{
  "status": "success",
  "code": 200,
  "message": "Password has been changed successfully"
}
```

### 4. Audit Trail Service (`/api/v1/audit-trail`)

#### Get Audit Trail

```http
GET /api/v1/audit-trail
```

**Description**: Retrieve audit trail with optional filtering

**Query Parameters:**

- `employee_id` (optional): Filter by employee ID
- `action_type` (optional): Filter by action type (CREATE, READ, UPDATE, DELETE, LOGIN, LOGOUT)
- `entity_type` (optional): Filter by entity type
- `entity_id` (optional): Filter by entity ID
- `start_date` (optional): Filter by start date
- `end_date` (optional): Filter by end date
- `limit` (optional): Number of records (default: 100, max: 1000)
- `offset` (optional): Number of records to skip (default: 0)

**Response:**

```json
[
  {
    "id": "audit-uuid",
    "employee_id": "employee-uuid",
    "action_type": "CREATE",
    "entity_type": "employees",
    "entity_id": "entity-uuid",
    "old_value": null,
    "new_value": "{\"name\": \"John Doe\"}",
    "ip_address": "192.168.1.1",
    "user_agent": "Mozilla/5.0...",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

#### Get Recent Audit Entries

```http
GET /api/v1/audit-trail/recent
```

**Description**: Get recent audit trail entries

**Query Parameters:**

- `limit` (optional): Number of entries (default: 20, max: 100)

**Response:**

```json
[
  {
    "id": "audit-uuid",
    "employee_id": "employee-uuid",
    "employee_name": "John Doe",
    "action_type": "CREATE",
    "entity_type": "employees",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

#### Get System Audit Summary

```http
GET /api/v1/audit-trail/system/summary
```

**Description**: Get system-wide audit summary

**Query Parameters:**

- `days` (optional): Number of days to look back (default: 30, max: 365)

**Response:**

```json
{
  "total_actions": 1500,
  "actions_by_type": {
    "CREATE": 500,
    "READ": 800,
    "UPDATE": 150,
    "DELETE": 50
  },
  "actions_by_entity": {
    "employees": 800,
    "rotations": 400,
    "campaigns": 300
  },
  "top_employees": [
    {
      "employee_id": "uuid",
      "count": 150
    }
  ]
}
```

### 5. Rotation Management Service (`/api/v1/rotations`)

#### Get All Rotations

```http
GET /api/v1/rotations
```

**Description**: Retrieve all rotations

**Response:**

```json
[
  {
    "rotation_id": "uuid",
    "name": "Morning Shift",
    "description": "Early morning rotation",
    "start_date": "2024-01-01",
    "end_date": "2024-12-31",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

#### Create Rotation

```http
POST /api/v1/rotations
```

**Description**: Create a new rotation

**Headers**: `Authorization: Bearer <token>`

**Request Body:**

```json
{
  "name": "Night Shift",
  "description": "Late night rotation",
  "start_date": "2024-01-01",
  "end_date": "2024-12-31"
}
```

**Response:**

```json
{
  "rotation_id": "new-uuid",
  "name": "Night Shift",
  "description": "Late night rotation",
  "start_date": "2024-01-01",
  "end_date": "2024-12-31"
}
```

### 6. Role Management Service (`/api/v1/roles`)

#### Get All Roles

```http
GET /api/v1/roles
```

**Description**: Retrieve all available roles

**Response:**

```json
[
  {
    "role_id": "uuid",
    "role_name": "Administrator",
    "role": "admin",
    "description": "Full system access",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

#### Create Role

```http
POST /api/v1/roles
```

**Description**: Create a new role

**Headers**: `Authorization: Bearer <token>`

**Request Body:**

```json
{
  "role_name": "Team Lead",
  "role": "team_lead",
  "description": "Team management access"
}
```

**Response:**

```json
{
  "role_id": "new-uuid",
  "role_name": "Team Lead",
  "role": "team_lead",
  "description": "Team management access"
}
```

### 7. Notification Service (`/api/v1/notifications`)

#### Get Notifications by User

```http
GET /api/v1/notifications/user/{user_id}
```

**Description**: Retrieve notifications for a specific user

**Path Parameters:**

- `user_id`: User UUID

**Response:**

```json
[
  {
    "id": "notification-uuid",
    "user_id": "user-uuid",
    "type": "schedule_change",
    "title": "Schedule Updated",
    "message": "Your schedule has been updated",
    "read": false,
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

#### Create Notification

```http
POST /api/v1/notifications
```

**Description**: Create a new notification

**Request Body:**

```json
{
  "user_id": "user-uuid",
  "type": "general",
  "title": "System Maintenance",
  "message": "System will be down for maintenance"
}
```

**Response:**

```json
{
  "id": "new-notification-uuid",
  "user_id": "user-uuid",
  "type": "general",
  "title": "System Maintenance",
  "message": "System will be down for maintenance",
  "read": false,
  "created_at": "2024-01-01T00:00:00Z"
}
```

## 📊 Data Models

### Employee Model

```json
{
  "id": "uuid",
  "name": "string",
  "email_address": "email",
  "location": "string",
  "building_name": "string",
  "designation": "string",
  "campaign": "integer",
  "floor": "string",
  "lob": "string",
  "workdays": "text",
  "managers": "text",
  "it_tags": "text",
  "effective_from": "date",
  "effective_to": "date",
  "created_at": "datetime",
  "updated_at": "datetime",
  "external_employee_id": "string",
  "password": "string (hashed)"
}
```

### Role Model

```json
{
  "role_id": "uuid",
  "role_name": "string",
  "role": "string",
  "description": "text",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Rotation Model

```json
{
  "rotation_id": "uuid",
  "name": "string",
  "description": "text",
  "start_date": "date",
  "end_date": "date",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Audit Trail Model

```json
{
  "id": "uuid",
  "employee_id": "uuid",
  "action_type": "string",
  "entity_type": "string",
  "entity_id": "uuid",
  "old_value": "json",
  "new_value": "json",
  "ip_address": "string",
  "user_agent": "string",
  "created_at": "datetime"
}
```

## 💡 Examples

### Complete Employee Creation Flow

1. **Create Employee**

```bash
curl -X POST "http://localhost:8000/api/v1/create-new-employees" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email_address": "john@company.com",
    "designation": "Software Engineer",
    "location": "New York",
    "role_ids": ["role-uuid-1"]
  }'
```

2. **Assign to Rotation**

```bash
curl -X POST "http://localhost:8000/api/v1/employee-rotations" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "employee_id": "employee-uuid",
    "rotation_id": "rotation-uuid",
    "effective_from": "2024-01-01"
  }'
```

### Authentication Flow

1. **Login**

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john@company.com",
    "password": "password123"
  }'
```

2. **Use Token**

```bash
curl -X GET "http://localhost:8000/api/v1/get-all-employees" \
  -H "Authorization: Bearer JWT_TOKEN_FROM_LOGIN"
```

### Error Handling Example

```bash
# Invalid token
curl -X GET "http://localhost:8000/api/v1/get-all-employees" \
  -H "Authorization: Bearer invalid-token"
```

**Response:**

```json
{
  "detail": "Could not validate credentials",
  "message": "Could not validate credentials",
  "type": "auth_error"
}
```

## 🔧 Testing

### Test Endpoints

Use the provided test scripts:

```bash
# Test password features
python test_password_features.py

# Test audit trail
python debug_audit_verification.py

# Test database connection
python check_db.py
```

### API Testing Tools

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **Postman**: Import the provided collection
- **cURL**: Command-line testing

## 📝 Notes

- All timestamps are in ISO 8601 format
- UUIDs are used for all IDs
- JWT tokens expire after 24 hours by default
- Password requirements: minimum 8 characters, uppercase, lowercase, number, special character
- OTP expires after 10 minutes
- Maximum pagination limit is 1000 records

---

For more information, visit the [main README](README.md) or contact the development team.
