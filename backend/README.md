# Quantanite WFM Backend - Mock API

This is the backend API for the Workforce Management (WFM) system with comprehensive mock endpoints for all modules.

## Features

### 🏗️ **Complete Mock API System**

- **Employee Management** - CRUD operations, availability, preferences
- **Scheduling** - Schedule generation, shift management, optimization
- **Leave Management** - Holiday requests with approval workflow
- **Shift Swap** - Shift exchange requests between employees
- **Reports & Analytics** - Performance metrics, cost analysis, coverage reports
- **Notifications** - User notification system
- **Dashboard** - Overview data and recent activities

### 📊 **Mock Data Features**

- Realistic data generation with 20+ employees
- Weekly schedules with shifts and breaks
- Holiday requests with approval workflow
- Shift swap requests between employees
- Performance analytics and reports
- User notifications system

### 🔍 **Activity Logging & Audit Trail**

- Comprehensive activity logging for all CRUD operations
- Automatic middleware-based logging for API requests
- Manual logging utilities for custom scenarios
- Login/logout activity tracking
- IP address and user agent tracking
- Flexible filtering and querying capabilities
- Employee and system-wide activity summaries

## API Structure

### Base URL

```
http://localhost:8000/api/v1
```

### Available Endpoints

#### Employee Management

- `GET /employees` - Get all employees
- `GET /employees/{id}` - Get employee by ID
- `POST /employees` - Create new employee
- `PUT /employees/{id}` - Update employee
- `DELETE /employees/{id}` - Delete employee
- `GET /employees/{id}/availability` - Get employee availability
- `PUT /employees/{id}/availability` - Update employee availability
- `GET /employees/{id}/preferences` - Get employee preferences
- `PUT /employees/{id}/preferences` - Update employee preferences

#### Scheduling

- `GET /schedules` - Get all schedules
- `GET /schedules/{id}` - Get schedule by ID
- `POST /schedules` - Create new schedule
- `PUT /schedules/{id}` - Update schedule
- `DELETE /schedules/{id}` - Delete schedule
- `POST /schedules/generate` - Generate new schedule
- `GET /shifts` - Get shifts for date range
- `PUT /shifts/{id}` - Update shift
- `GET /activities` - Get available activities
- `POST /schedules/{id}/optimize` - Optimize schedule

#### Shift Swap

- `GET /shift-swaps` - Get shift swap requests
- `POST /shift-swaps` - Create shift swap request
- `PUT /shift-swaps/{id}` - Update shift swap request
- `DELETE /shift-swaps/{id}` - Delete shift swap request

#### Leave Management

- `GET /holiday-requests` - Get holiday requests
- `GET /holiday-requests/{id}` - Get holiday request by ID
- `POST /holiday-requests` - Create holiday request
- `PUT /holiday-requests/{id}` - Update holiday request status
- `DELETE /holiday-requests/{id}` - Delete holiday request
- `GET /holiday-requests/pending` - Get pending requests
- `GET /holiday-requests/approved` - Get approved requests
- `GET /holiday-requests/rejected` - Get rejected requests

#### Reports & Analytics

- `GET /analytics/schedule` - Get schedule analytics
- `GET /analytics/employee/{id}` - Get employee performance
- `GET /analytics/cost` - Get cost analysis
- `GET /analytics/coverage` - Get coverage report
- `GET /reports/utilization` - Get utilization report
- `GET /reports/overtime` - Get overtime report
- `GET /reports/attendance` - Get attendance report

#### Notifications

- `GET /notifications` - Get user notifications
- `GET /notifications/{id}` - Get notification by ID
- `POST /notifications` - Create notification
- `PUT /notifications/{id}` - Mark notification as read
- `PUT /notifications/mark-all-read` - Mark all as read
- `DELETE /notifications/{id}` - Delete notification
- `GET /notifications/unread` - Get unread notifications
- `GET /notifications/read` - Get read notifications
- `GET /notifications/type/{type}` - Get notifications by type

#### Shift Codes Management

- `GET /shift-codes` - Get all shift codes with employee names
- `GET /shift-codes/{id}` - Get shift code by ID with employee name
- `POST /shift-codes` - Create new shift code
- `PUT /shift-codes/{id}` - Update shift code
- `DELETE /shift-codes/{id}` - Delete shift code
- `GET /shift-codes/search` - Search shift codes by name or payroll code
- `GET /shift-codes/summary` - Get shift codes summary statistics

**Shift Codes Features:**

- Auto-generated UUID for `code_id`
- Employee reference for `updated_by` field (displays employee name)
- Comprehensive boolean flags for shift properties
- Color coding for UI display
- Payroll system integration codes
- Audit trail logging for all operations

#### Activity Logs & Audit Trail

- `GET /activity-logs` - Get activity logs with filtering
- `GET /activity-logs/{id}` - Get specific activity log
- `GET /activity-logs/employee/{employee_id}/summary` - Get employee activity summary
- `GET /activity-logs/system/summary` - Get system activity summary
- `GET /activity-logs/recent` - Get recent activities
- `POST /activity-logs/log` - Manually create activity log (for testing)

#### Comprehensive Audit Trail System

The WFM system includes a comprehensive audit trail that automatically tracks all CRUD operations across all modules:

**Core Audit Trail Endpoints:**

- `GET /audit-trail` - Get all audit trail entries with filtering
- `GET /audit-trail/{log_id}` - Get specific audit trail entry
- `GET /audit-trail/module/{entity_type}` - Get audit logs for specific module (e.g., shift_codes, employees)
- `GET /audit-trail/entity/{entity_type}/{entity_id}/history` - Get change history for specific entity
- `GET /audit-trail/entity/{entity_type}/{entity_id}/last-action` - Get last action on specific entity
- `GET /audit-trail/recent` - Get recent audit trail entries
- `GET /audit-trail/employee/{employee_id}/summary` - Get employee audit summary
- `GET /audit-trail/system/summary` - Get system-wide audit summary

**Audit Trail Features:**

- **Automatic Logging**: All CRUD operations are automatically logged
- **Employee Tracking**: Every action is linked to the employee who performed it
- **Change History**: Complete before/after state preservation for updates
- **Entity Identification**: All logs are tagged with entity type and ID
- **Timestamp Accuracy**: Server-side timestamping for all actions
- **Data Serialization**: Automatic handling of complex data types
- **IP & User Agent**: Optional tracking of request source information

**Supported Entity Types:**

- `employees` - Employee management operations
- `shift_codes` - Shift code CRUD operations
- `rotations` - Rotation management
- `campaigns` - Campaign operations
- `absence_types` - Absence type management
- `employee_rotations` - Employee rotation assignments
- And more...

**Example Audit Trail Entry:**

```json
{
  "id": "uuid-here",
  "employee_id": "employee-uuid",
  "action_type": "UPDATE",
  "entity_type": "shift_codes",
  "entity_id": "shift-code-uuid",
  "old_value": { "name": "Old Name", "color": "#FF0000" },
  "new_value": { "name": "New Name", "color": "#00FF00" },
  "created_at": "2024-01-15T10:30:00Z"
}
```

#### Dashboard

- `GET /dashboard/overview` - Get dashboard overview
- `GET /dashboard/activities` - Get recent activities

## Installation & Setup

### Prerequisites

- Python 3.8+
- pip

### Installation

1. **Clone the repository**

```bash
cd backend
```

2. **Create virtual environment**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Run the server**

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Environment Variables

Create a `.env` file in the backend directory:

```env
DATABASE_URL=postgresql://user:pass@localhost:5432/wfm
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## API Documentation

### Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Example API Calls

#### Get All Employees

```bash
curl -X GET "http://localhost:8000/api/v1/employees"
```

#### Create New Employee

```bash
curl -X POST "http://localhost:8000/api/v1/employees" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john.doe@company.com",
    "role": "Agent",
    "department": "Customer Service",
    "contract_hours": 40,
    "max_hours": 48,
    "hourly_rate": 18.50,
    "skills": ["Phone Support", "Chat Support"]
  }'
```

#### Get Schedule Analytics

```bash
curl -X GET "http://localhost:8000/api/v1/analytics/schedule?start_date=2024-01-01&end_date=2024-01-31"
```

## Mock Data Structure

### Employee Data

```json
{
  "id": "emp_1",
  "name": "Employee 1",
  "email": "employee1@company.com",
  "role": "Agent",
  "department": "Customer Service",
  "contract_hours": 40,
  "max_hours": 48,
  "hourly_rate": 18.5,
  "skills": ["Phone Support", "Chat Support"],
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### Schedule Data

```json
{
  "id": "schedule_1234567890",
  "name": "Weekly Schedule",
  "start_date": "2024-01-01",
  "end_date": "2024-01-07",
  "shifts": [...],
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "version": 1,
  "status": "draft"
}
```

### Holiday Request Data

```json
{
  "id": "holiday_1",
  "employee_id": "emp_1",
  "employee_name": "Employee 1",
  "start_date": "2024-02-15",
  "end_date": "2024-02-16",
  "reason": "Family vacation",
  "type": "vacation",
  "status": "pending",
  "requested_at": "2024-01-10T10:00:00Z"
}
```

## Frontend Integration

The backend is configured with CORS to allow frontend integration:

```javascript
// Example frontend API call
const response = await fetch("http://localhost:8000/api/v1/employees", {
  method: "GET",
  headers: {
    "Content-Type": "application/json",
  },
});
const employees = await response.json();
```

## Development

### Project Structure

```
backend/
├── main.py                 # FastAPI application
├── requirements.txt        # Dependencies
├── core/
│   ├── database.py        # Database connection
│   └── mock_data.py       # Mock data generation
├── users/
│   ├── routes.py          # User/Employee routes
│   ├── services.py        # Business logic
│   └── schemas.py         # Pydantic models
├── scheduling/
│   ├── routes.py          # Scheduling routes
│   ├── services.py        # Business logic
│   └── schemas.py         # Pydantic models
├── leave/
│   ├── routes.py          # Leave management routes
│   ├── services.py        # Business logic
│   └── schemas.py         # Pydantic models
├── reports/
│   ├── routes.py          # Reports routes
│   ├── services.py        # Business logic
│   └── schemas.py         # Pydantic models
├── notifications/
│   ├── routes.py          # Notifications routes
│   ├── services.py        # Business logic
│   └── schemas.py         # Pydantic models
├── shift_codes/
│   ├── routes.py          # Shift codes routes
│   ├── services.py        # Business logic
│   └── schemas.py         # Pydantic models
└── queries/               # SQL queries (for real DB)
```

### Adding New Endpoints

1. **Create schemas** in the appropriate module's `schemas.py`
2. **Add services** in the module's `services.py`
3. **Create routes** in the module's `routes.py`
4. **Include router** in `main.py`

### Testing

The API can be tested using:

- **Swagger UI**: http://localhost:8000/docs
- **curl commands**
- **Postman**
- **Frontend integration**

## Production Considerations

When moving to production:

1. **Replace mock data** with real database queries
2. **Add authentication** and authorization
3. **Implement proper error handling**
4. **Add logging** and monitoring
5. **Set up proper CORS** configuration
6. **Add rate limiting**
7. **Implement caching** strategies
8. **Add API versioning**

## Support

For questions or issues:

- Check the API documentation at `/docs`
- Review the mock data structure in `core/mock_data.py`
- Test endpoints using the interactive documentation
