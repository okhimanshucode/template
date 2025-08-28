# 🚀 Quantanite WFM Tool - Microservice Architecture

A comprehensive Workforce Management (WFM) system built with FastAPI, featuring a microservice architecture for scalable workforce operations management.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.68+-green.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-12+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [API Documentation](#api-documentation)
- [Database Schema](#database-schema)
- [Security Features](#security-features)
- [Development](#development)
- [Testing](#testing)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [License](#license)

## 🎯 Overview

The Quantanite WFM Tool is a modern, scalable workforce management system designed to handle complex scheduling, employee management, and operational workflows. Built with a microservice architecture, it provides:

- **Employee Management**: Complete employee lifecycle management
- **Scheduling & Rotations**: Advanced scheduling with rotation patterns
- **Audit & Compliance**: Comprehensive audit trails and activity logging
- **Authentication & Security**: Secure authentication with role-based access control
- **Notifications**: Real-time notification system
- **Reporting & Analytics**: Comprehensive reporting capabilities

## 🏗️ Architecture

### Microservice Structure

```
WFM System
├── 🔐 Authentication Service (auth/)
├── 👥 Employee Management Service (employees/)
├── 📅 Scheduling Service (scheduling/)
├── 🔄 Rotation Management Service (rotations/)
├── 👤 Employee Rotations Service (employee_rotations/)
├── 📊 Audit Trail Service (audit/)
├── 🔔 Notifications Service (notifications/)
├── 📈 Reports & Analytics Service (reports/)
├── 🏖️ Leave Management Service (leave/)
├── 🎯 Campaign Management Service (campaigns/)
├── 🏷️ Shift Codes Service (shift_codes/)
├── ❌ Absence Types Service (absence_types/)
├── 💰 Payroll Codes Service (payroll_codes/)
└── 🎭 Role Management Service (roles/)
```

### Core Components

- **API Gateway**: FastAPI-based main application with middleware
- **Database Layer**: PostgreSQL with connection pooling
- **Authentication**: JWT-based authentication with role-based access control
- **Audit System**: Comprehensive activity logging and audit trails
- **Email Service**: SMTP-based notification system
- **Security**: Bcrypt password hashing and OTP management

## ✨ Features

### 🔐 Authentication & Security

- JWT-based authentication
- Role-based access control (RBAC)
- Secure password hashing with bcrypt
- OTP-based password reset
- Session management

### 👥 Employee Management

- Employee CRUD operations
- Bulk employee creation
- Role assignments
- Campaign assignments
- Availability management
- Preferences management

### 📅 Scheduling & Rotations

- Advanced rotation patterns
- Week and day-level scheduling
- Employee rotation assignments
- Shift code management
- Absence type handling

### 🔍 Audit & Compliance

- Comprehensive activity logging
- User action tracking
- Entity change history
- Audit trail queries
- Compliance reporting

### 🔔 Notifications

- Real-time notifications
- Email notifications
- Notification preferences
- Read/unread status tracking

### 📊 Reporting & Analytics

- Employee analytics
- Schedule analytics
- Rotation analytics
- System-wide summaries
- Custom report generation

## 🛠️ Tech Stack

### Backend

- **Python 3.8+**: Core programming language
- **FastAPI**: Modern, fast web framework
- **PostgreSQL**: Primary database
- **psycopg2**: PostgreSQL adapter
- **Pydantic**: Data validation and serialization
- **JWT**: Authentication tokens

### Security

- **bcrypt**: Password hashing
- **passlib**: Password hashing utilities
- **python-jose**: JWT handling

### Utilities

- **python-dotenv**: Environment variable management
- **uuid**: Unique identifier generation
- **datetime**: Date and time handling

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- PostgreSQL 12 or higher
- Git

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/your-username/quantanite-wfm-tool.git
   cd quantanite-wfm-tool
   ```

2. **Set up Python environment**

   ```bash
   cd backend
   python -m venv venv

   # On Windows
   venv\Scripts\activate

   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration**

   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

5. **Database Setup**

   ```bash
   # Run database setup script
   python fix_schema.py

   # Verify database connection
   python check_db.py
   ```

6. **Start the application**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

### Environment Variables

Create a `.env` file in the backend directory:

```env
# Database Configuration
DB_HOST=localhost
DB_DATABASE=your_database_name
DB_USERNAME=your_username
DB_PASSWORD=your_password
DB_PORT=5432

# Email Configuration (for OTP and notifications)
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# JWT Configuration
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

## 📚 API Documentation

### Base URL

```
http://localhost:8000
```

### Interactive API Docs

- **Swagger UI**: `/docs`
- **ReDoc**: `/redoc`
- **OpenAPI JSON**: `/openapi.json`

### Service Endpoints

#### Authentication Service

```
POST /api/v1/auth/login          # Employee login
POST /api/v1/auth/logout         # Employee logout
GET  /api/v1/auth/me            # Get current employee info
POST /api/v1/auth/refresh       # Refresh access token
```

#### Employee Management Service

```
GET    /api/v1/get-all-employees           # Get all employees
POST   /api/v1/create-new-employees        # Create new employee
PUT    /api/v1/update-employees/{id}       # Update employee
DELETE /api/v1/delete-employees/{id}       # Delete employee
POST   /api/v1/forgot-password             # Forgot password
POST   /api/v1/reset-password              # Reset password
```

#### Audit Trail Service

```
GET /api/v1/audit-trail                    # Get audit trail
GET /api/v1/audit-trail/{id}              # Get specific audit entry
GET /api/v1/audit-trail/recent            # Get recent audit entries
GET /api/v1/audit-trail/system/summary    # System audit summary
```

#### Rotation Management Service

```
GET    /api/v1/rotations                   # Get all rotations
POST   /api/v1/rotations                   # Create rotation
PUT    /api/v1/rotations/{id}              # Update rotation
DELETE /api/v1/rotations/{id}              # Delete rotation
```

### Authentication

Most endpoints require authentication. Include the JWT token in the Authorization header:

```bash
Authorization: Bearer <your-jwt-token>
```

## 🗄️ Database Schema

### Core Tables

#### employees

- Primary employee information
- Authentication details
- Role assignments
- Campaign assignments

#### roles

- Role definitions
- Role descriptions
- Access permissions

#### user_roles

- Many-to-many relationship between employees and roles
- Role assignment tracking

#### rotations

- Rotation definitions
- Schedule patterns
- Configuration settings

#### rotation_weeks

- Week-level rotation configuration
- Week numbering and patterns

#### rotation_days

- Day-level rotation configuration
- Shift assignments
- Time patterns

#### employee_rotations

- Employee-rotation assignments
- Assignment tracking
- Effective dates

#### audit_trail

- Activity logging
- User action tracking
- Entity change history

### Database Setup

Run the database setup script to create required tables and constraints:

```bash
python fix_schema.py
```

## 🔒 Security Features

### Password Security

- **Bcrypt Hashing**: Industry-standard password hashing
- **Salt Generation**: Automatic salt generation
- **Strength Validation**: Comprehensive password requirements
- **OTP Management**: Secure one-time passwords

### Authentication

- **JWT Tokens**: Secure token-based authentication
- **Role-Based Access Control**: Granular permission management
- **Session Management**: Secure session handling
- **Audit Logging**: Complete activity tracking

### Data Protection

- **Input Validation**: Pydantic-based data validation
- **SQL Injection Prevention**: Parameterized queries
- **XSS Protection**: Input sanitization
- **CSRF Protection**: Built-in FastAPI security

## 🧪 Testing

### Run Tests

```bash
# Test password features
python test_password_features.py

# Test audit trail functionality
python debug_audit_verification.py

# Test database connection
python check_db.py
```

### Test Coverage

- Password management features
- Audit trail functionality
- Database operations
- API endpoints
- Security features

## 🚀 Development

### Project Structure

```
backend/
├── auth/                 # Authentication service
├── employees/            # Employee management service
├── rotations/            # Rotation management service
├── audit/                # Audit trail service
├── notifications/        # Notification service
├── core/                 # Core utilities and middleware
├── tests/                # Test files
├── main.py              # Main application entry point
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

### Adding New Services

1. **Create service directory**

   ```bash
   mkdir new_service
   cd new_service
   ```

2. **Create service files**

   - `__init__.py`
   - `routes.py`
   - `schemas.py`
   - `services.py`

3. **Register in main.py**
   ```python
   from new_service.routes import router as new_service_router
   app.include_router(new_service_router, prefix="/api/v1", tags=["new-service"])
   ```

### Code Style

- Follow PEP 8 guidelines
- Use type hints
- Document functions and classes
- Follow FastAPI best practices

## 📦 Deployment

### Production Considerations

1. **Environment Variables**

   - Use production database credentials
   - Set secure JWT secret keys
   - Configure production SMTP settings

2. **Database**

   - Use production PostgreSQL instance
   - Configure connection pooling
   - Set up database backups

3. **Security**
   - Enable HTTPS
   - Configure CORS properly
   - Set up rate limiting
   - Monitor security logs

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment-Specific Configs

- **Development**: Local database, debug mode
- **Staging**: Staging database, limited debug
- **Production**: Production database, no debug

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```
3. **Make your changes**
4. **Add tests** for new functionality
5. **Commit your changes**
   ```bash
   git commit -m 'Add amazing feature'
   ```
6. **Push to the branch**
   ```bash
   git push origin feature/amazing-feature
   ```
7. **Open a Pull Request**

### Contribution Guidelines

- Follow the existing code style
- Add tests for new features
- Update documentation
- Ensure all tests pass
- Follow security best practices

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Getting Help

- **Documentation**: Check this README and inline code comments
- **Issues**: Create an issue on GitHub
- **Discussions**: Use GitHub Discussions for questions

### Common Issues

1. **Database Connection**: Check `.env` configuration
2. **Authentication**: Verify JWT token format
3. **Email**: Check SMTP configuration
4. **Dependencies**: Ensure all packages are installed

### Debug Tools

- **Database Check**: `python check_db.py`
- **Schema Fix**: `python fix_schema.py`
- **Audit Verification**: `python debug_audit_verification.py`

## 🔮 Roadmap

### Upcoming Features

- [ ] Real-time WebSocket notifications
- [ ] Advanced analytics dashboard
- [ ] Mobile app support
- [ ] Integration with external HR systems
- [ ] Advanced reporting engine
- [ ] Multi-tenant support

### Performance Improvements

- [ ] Redis caching layer
- [ ] Database query optimization
- [ ] Async processing improvements
- [ ] Load balancing support

---

**Built with ❤️ by the Quantanite Team**

For more information, visit our [documentation](docs/) or contact us at [support@quantanite.com](mailto:support@quantanite.com).
