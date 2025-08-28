# Database Setup Guide

## Prerequisites

- PostgreSQL database running
- Database connection configured in `.env` file

## Required Environment Variables

```env
DB_HOST=localhost
DB_DATABASE=your_database_name
DB_USERNAME=your_username
DB_PASSWORD=your_password
DB_PORT=5432
```

## Database Schema Setup

### 1. Create Required Tables

The application expects the following tables to exist:

#### employees table

```sql
CREATE TABLE IF NOT EXISTS employees (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email_address VARCHAR(255) UNIQUE NOT NULL,
    location VARCHAR(255),
    building_name VARCHAR(255),
    designation VARCHAR(255),
    campaign VARCHAR(255),
    floor VARCHAR(255),
    lob VARCHAR(255),
    workdays TEXT,
    managers TEXT,
    it_tags TEXT,
    effective_from DATE,
    effective_to DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    team_id UUID,
    external_employee_id VARCHAR(255),
    password VARCHAR(255)
);
```

#### roles table

```sql
CREATE TABLE IF NOT EXISTS roles (
    role_id VARCHAR(255) PRIMARY KEY,
    role_name VARCHAR(255) NOT NULL,
    role VARCHAR(255) NOT NULL,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### user_roles table (for many-to-many role assignments)

```sql
CREATE TABLE IF NOT EXISTS user_roles (
    id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    role_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    FOREIGN KEY (user_id) REFERENCES employees(id) ON DELETE CASCADE,
    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE CASCADE,
    UNIQUE(user_id, role_id)
);
```

### 2. Insert Sample Data

#### Sample Roles

```sql
INSERT INTO roles (role_id, role_name, role, description) VALUES
('role-001', 'Administrator', 'admin', 'Full system access'),
('role-002', 'Manager', 'manager', 'Team management access'),
('role-003', 'Employee', 'employee', 'Basic employee access');
```

#### Sample Employees

```sql
INSERT INTO employees (id, name, email_address, designation) VALUES
(gen_random_uuid(), 'John Doe', 'john.doe@company.com', 'Software Engineer'),
(gen_random_uuid(), 'Jane Smith', 'jane.smith@company.com', 'Team Lead');
```

#### Sample Role Assignments

```sql
-- Assign roles to employees (replace with actual UUIDs from your employees table)
INSERT INTO user_roles (id, user_id, role_id) VALUES
(gen_random_uuid(), 'employee-uuid-1', 'role-003'),
(gen_random_uuid(), 'employee-uuid-2', 'role-002');
```

## Running the Application

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Start the backend server:

```bash
uvicorn main:app --reload
```

3. The API will be available at `http://localhost:8000`

## API Endpoints

- **Employees**: `/api/v1/get-all-employees`
- **Roles**: `/api/v1/roles`
- **Authentication**: `/api/v1/auth/login`

## Testing

You can test the API using the provided Postman collection: `WFM_API_Postman_Collection.json`

## Troubleshooting

### Common Issues

1. **Database Connection Error**: Check your `.env` file and database credentials
2. **Table Not Found**: Run the table creation scripts above
3. **Foreign Key Constraint Error**: Ensure the roles table exists and has data
4. **Many-to-Many Relationship**: The system now supports employees having multiple roles through the user_roles table

### Logs

Check the console output for detailed error messages and database connection status.

## Key Changes from Previous Version

- **Removed**: `role_id` column from employees table
- **Added**: `user_roles` junction table for many-to-many relationship
- **Enhanced**: Employees can now have multiple roles
- **Improved**: Role assignments are managed separately from employee data
