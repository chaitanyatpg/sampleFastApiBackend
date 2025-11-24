# FastAPI Application

A production-ready FastAPI application with Oracle support and clean architecture. 

## Project Structure

```
├── app/
│   ├── __init__.py
│   ├── api/                    # API routes and endpoints
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── core/                   # Core application configuration
│   │   ├── __init__.py
│   │   ├── app.py             # FastAPI app factory
│   │   └── config.py          # Application settings
│   ├── database/              # Database connections and utilities
│   │   ├── __init__.py
│   │   └── oracle.py          # Oracle database connection
│   ├── models/                # Pydantic models and schemas
│   │   ├── __init__.py
│   │   └── margin_account_summary_schema.py
│   ├── repositories/          # Data access layer
│   │   ├── __init__.py
│   │   └── base.py
│   ├── services/              # Business logic layer
│   │   ├── __init__.py
│   │   └── base.py
│   └── utils/                 # Utility functions and helpers
│       └── __init__.py
├── tests/                     # Test files
├── docs/                      # Documentation
├── main.py                    # Application entry point
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
└── README.md
```

## Features

- ⚡ **FastAPI** - Modern, fast web framework for Python
- 🏛️ **Oracle Database Support** - SQLAlchemy with manual session management
- 🏗️ **Clean Architecture** - Service and Repository pattern implementation
- 📚 **Auto-generated Documentation** - Swagger UI and ReDoc
- ⚙️ **Configuration Management** - Environment-based settings
- 🧪 **Testing Ready** - Pytest configuration included
- 🔒 **Security** - JWT authentication ready
- 🚀 **Production Ready** - CORS, middleware, health checks, and comprehensive logging

## Quick Start

### Prerequisites

- Python 3.8+
- Oracle Client (for Oracle database connectivity)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd fastapi-app
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Run the application:
```bash
python main.py
```

The application will be available at:
- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `PROJECT_NAME` | Application name | FastAPI Application |
| `ORACLE_HOST` | Oracle database host | localhost |
| `ORACLE_PORT` | Oracle database port | 1521 |
| `ORACLE_SERVICE_NAME` | Oracle service name | ORCL |
| `ORACLE_USER` | Oracle username | |
| `ORACLE_PASSWORD` | Oracle password | |
| `SECRET_KEY` | JWT secret key | your-secret-key-change-this |

## Development

### Running Tests
```bash
pytest
```

### Code Formatting
```bash
black .
isort .
flake8
```

### Adding New Features

1. **Models**: Add Pydantic schemas in `app/models/`
2. **Repositories**: Implement data access in `app/repositories/`
3. **Services**: Add business logic in `app/services/`
4. **Routes**: Create API endpoints in `app/api/`

## API Documentation

Once the application is running, visit:
- http://localhost:8000/docs for Swagger UI
- http://localhost:8000/redoc for ReDoc documentation

## License

This project is licensed under the MIT License.