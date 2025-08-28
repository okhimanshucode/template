# 🤝 Contributing to Quantanite WFM Tool

Thank you for your interest in contributing to the Quantanite WFM Tool! This document provides guidelines and information for contributors.

## 📋 Table of Contents

- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Code Style Guidelines](#code-style-guidelines)
- [Testing Guidelines](#testing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Issue Reporting](#issue-reporting)
- [Code Review Process](#code-review-process)
- [Release Process](#release-process)

## 🚀 Getting Started

### Prerequisites

Before contributing, ensure you have:

- Python 3.8 or higher
- PostgreSQL 12 or higher
- Git
- Basic understanding of FastAPI and microservices

### Fork and Clone

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/your-username/quantanite-wfm-tool.git
   cd quantanite-wfm-tool
   ```
3. **Add the upstream remote**:
   ```bash
   git remote add upstream https://github.com/original-owner/quantanite-wfm-tool.git
   ```

## 🛠️ Development Setup

### Environment Setup

1. **Create virtual environment**:
   ```bash
   cd backend
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # If available
   ```

3. **Environment configuration**:
   ```bash
   cp .env.example .env
   # Edit .env with your local database credentials
   ```

4. **Database setup**:
   ```bash
   python fix_schema.py
   python check_db.py
   ```

### Pre-commit Hooks

Install pre-commit hooks for code quality:

```bash
pip install pre-commit
pre-commit install
```

## 📝 Code Style Guidelines

### Python Code Style

- **Follow PEP 8**: Use `black` for code formatting
- **Type hints**: Use type hints for all function parameters and return values
- **Docstrings**: Use Google-style docstrings for all public functions
- **Line length**: Maximum 88 characters (black default)

### FastAPI Best Practices

- **Response models**: Always define response models using Pydantic
- **Error handling**: Use proper HTTP status codes and error responses
- **Validation**: Leverage Pydantic for request validation
- **Dependencies**: Use dependency injection for authentication and business logic

### Example Code Structure

```python
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel

router = APIRouter()

class ExampleResponse(BaseModel):
    """Example response model."""
    id: str
    name: str
    description: Optional[str] = None

@router.get("/example/{item_id}", response_model=ExampleResponse)
async def get_example_item(
    item_id: str,
    current_user: dict = Depends(get_current_user)
) -> ExampleResponse:
    """
    Get an example item by ID.
    
    Args:
        item_id: The ID of the item to retrieve
        current_user: The authenticated user
        
    Returns:
        ExampleResponse: The retrieved item
        
    Raises:
        HTTPException: If item not found
    """
    try:
        item = get_item_by_id(item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        return ExampleResponse(**item)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
```

### File Naming Conventions

- **Python files**: Use snake_case (e.g., `user_service.py`)
- **Directories**: Use snake_case (e.g., `user_management/`)
- **Classes**: Use PascalCase (e.g., `UserService`)
- **Functions**: Use snake_case (e.g., `get_user_by_id`)
- **Constants**: Use UPPER_SNAKE_CASE (e.g., `MAX_RETRY_ATTEMPTS`)

## 🧪 Testing Guidelines

### Test Structure

- **Unit tests**: Test individual functions and methods
- **Integration tests**: Test service interactions
- **API tests**: Test endpoint behavior
- **Database tests**: Test database operations

### Test Naming

```python
def test_create_user_with_valid_data():
    """Test user creation with valid input data."""
    pass

def test_create_user_with_invalid_email_raises_error():
    """Test user creation with invalid email raises validation error."""
    pass

def test_create_user_duplicate_email_raises_error():
    """Test user creation with duplicate email raises conflict error."""
    pass
```

### Test Coverage

- **Minimum coverage**: 80% for new code
- **Critical paths**: 100% coverage for authentication and security
- **Edge cases**: Test error conditions and boundary values
- **Mocking**: Use mocks for external dependencies

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=.

# Run specific test file
pytest tests/test_user_service.py

# Run with verbose output
pytest -v
```

## 🔄 Pull Request Process

### Before Submitting

1. **Ensure tests pass**:
   ```bash
   pytest
   ```

2. **Check code style**:
   ```bash
   black --check .
   flake8 .
   mypy .
   ```

3. **Update documentation** if needed

4. **Rebase on main**:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

### Pull Request Template

Use this template when creating a PR:

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] All tests pass locally

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No breaking changes
- [ ] Tests added/updated

## Screenshots (if applicable)
Add screenshots for UI changes

## Additional Notes
Any additional information
```

### Commit Message Format

Use conventional commit format:

```
type(scope): description

[optional body]

[optional footer]
```

Examples:
```
feat(auth): add OTP-based password reset
fix(employees): resolve bulk creation issue
docs(api): update authentication endpoints
test(audit): add comprehensive test coverage
```

## 🐛 Issue Reporting

### Bug Reports

When reporting bugs, include:

1. **Environment details**:
   - Python version
   - Operating system
   - Database version
   - Dependencies versions

2. **Steps to reproduce**:
   - Clear, step-by-step instructions
   - Sample data if applicable

3. **Expected vs actual behavior**:
   - What you expected to happen
   - What actually happened

4. **Error messages and logs**:
   - Full error traceback
   - Application logs

### Feature Requests

For feature requests:

1. **Clear description** of the feature
2. **Use case** and benefits
3. **Implementation suggestions** if applicable
4. **Priority level** (low/medium/high)

## 👀 Code Review Process

### Review Checklist

Reviewers should check:

- [ ] **Code quality**: Follows style guidelines
- [ ] **Functionality**: Implements requirements correctly
- [ ] **Testing**: Adequate test coverage
- [ ] **Documentation**: Updated and accurate
- [ ] **Security**: No security vulnerabilities
- [ ] **Performance**: No performance regressions

### Review Comments

- **Be constructive** and specific
- **Suggest alternatives** when possible
- **Ask questions** for clarification
- **Provide examples** for complex suggestions

## 🚀 Release Process

### Versioning

We use [Semantic Versioning](https://semver.org/):

- **MAJOR**: Breaking changes
- **MINOR**: New features, backward compatible
- **PATCH**: Bug fixes, backward compatible

### Release Checklist

Before releasing:

1. **Update version** in `main.py`
2. **Update changelog** with all changes
3. **Run full test suite**
4. **Update documentation**
5. **Create release tag**
6. **Deploy to staging**
7. **Deploy to production**

## 📚 Additional Resources

### Documentation

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://pydantic-docs.helpmanual.io/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

### Tools

- **Code formatting**: `black`, `isort`
- **Linting**: `flake8`, `pylint`
- **Type checking**: `mypy`
- **Testing**: `pytest`, `pytest-cov`
- **Pre-commit hooks**: `pre-commit`

### Community

- **GitHub Discussions**: For questions and discussions
- **Issues**: For bug reports and feature requests
- **Pull Requests**: For code contributions

## 🎯 Contribution Areas

We welcome contributions in these areas:

### High Priority
- **Security improvements**
- **Performance optimizations**
- **Test coverage**
- **Documentation**

### Medium Priority
- **New features**
- **Bug fixes**
- **Code refactoring**
- **API improvements**

### Low Priority
- **Code style improvements**
- **Minor documentation updates**
- **Example implementations**

## 🏆 Recognition

Contributors will be recognized in:

- **README.md** contributors section
- **Release notes**
- **Project documentation**
- **GitHub contributors graph**

---

Thank you for contributing to the Quantanite WFM Tool! Your contributions help make this project better for everyone.

For questions or support, please:
- Open a GitHub issue
- Start a GitHub discussion
- Contact the maintainers directly
