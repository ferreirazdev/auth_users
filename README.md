# User Authentication Service

A production-ready FastAPI application implementing user authentication with a clean, layered architecture following industry best practices.

## Architecture Overview

This project implements a **layered architecture** (also known as **onion architecture**) with clear separation of concerns. The architecture follows the **Repository Pattern** and **Dependency Injection** principles, ensuring maintainability, testability, and scalability.

### Design Principles

- **Separation of Concerns**: Each layer has a single, well-defined responsibility
- **Dependency Inversion**: High-level modules depend on abstractions, not concrete implementations
- **Single Responsibility**: Each class and module has one reason to change
- **Async-First**: Built with async/await throughout for optimal performance

## Project Structure

```
auth_user/
├── app/
│   ├── api/              # API layer - HTTP endpoints and request handling
│   ├── core/             # Core infrastructure - database, security utilities
│   ├── models/           # SQLAlchemy ORM models - database schema
│   ├── repositories/     # Data access layer - database operations
│   ├── schemas/          # Pydantic models - request/response validation
│   ├── services/         # Business logic layer - domain operations
│   └── main.py           # Application entry point
├── requirements.txt      # Python dependencies
└── Makefile             # Development commands
```

## Component Breakdown

### 1. **Core Infrastructure** (`app/core/`)

#### `database.py`
The database configuration and session management layer.

**Responsibilities:**
- Configures SQLAlchemy async engine with PostgreSQL (via asyncpg)
- Defines the declarative base for ORM models
- Creates async session factory for database operations
- Provides `get_db()` dependency for FastAPI dependency injection

**Key Features:**
- Async session management with proper lifecycle handling
- Connection pooling via SQLAlchemy engine
- Echo mode enabled for SQL query logging (development)

**Database URL Format:**
```
postgresql+asyncpg://user:password@host:port/database
```

#### `security.py`
Cryptographic utilities for password handling.

**Responsibilities:**
- Password hashing using bcrypt (via passlib)
- Password verification for authentication
- CryptContext configuration with bcrypt scheme

**Security Considerations:**
- Uses bcrypt, a proven password hashing algorithm
- Automatically handles salt generation
- Deprecated schemes are disabled for security

---

### 2. **Data Models** (`app/models/`)

#### `user.py`
SQLAlchemy ORM model representing the User entity.

**Structure:**
- `id`: Primary key (auto-incrementing integer)
- `email`: Unique, indexed string field for user identification
- `password`: Hashed password string (never stored in plain text)

**Design Decisions:**
- Uses SQLAlchemy 2.0 style with `Mapped` type hints
- Email field is unique and indexed for fast lookups
- Inherits from `Base` for declarative mapping

---

### 3. **API Schemas** (`app/schemas/`)

#### `user.py`
Pydantic models for request/response validation and serialization.

**Models:**

- **`UserCreate`**: Input schema for user registration
  - `email`: Validated email string (EmailStr type)
  - `password`: Plain text password (will be hashed)

- **`UserOut`**: Output schema for API responses
  - `id`: User identifier
  - `email`: User email address
  - Excludes password from responses (security best practice)
  - Uses `from_attributes=True` for ORM model conversion

**Benefits:**
- Automatic request validation
- Type safety with Pydantic
- Automatic OpenAPI schema generation
- Prevents password leakage in responses

---

### 4. **Repository Layer** (`app/repositories/`)

#### `user_repository.py`
Data access abstraction layer implementing the Repository Pattern.

**Responsibilities:**
- Encapsulates all database operations for User entity
- Provides a clean interface for data access
- Abstracts SQLAlchemy specifics from business logic

**Methods:**

- `get_by_email(email: str)`: Retrieves user by email (returns None if not found)
- `create(user: User)`: Persists new user to database and refreshes instance

**Design Benefits:**
- Makes business logic testable (can mock repository)
- Centralizes database queries
- Easy to swap database implementations
- Follows Single Responsibility Principle

---

### 5. **Service Layer** (`app/services/`)

#### `user_service.py`
Business logic layer containing domain operations.

**Responsibilities:**
- Implements user creation business rules
- Validates business constraints (e.g., email uniqueness)
- Orchestrates password hashing before persistence
- Coordinates between repository and security utilities

**Business Logic:**
- Checks for existing email before creation
- Raises `ValueError` for duplicate emails (caught by API layer)
- Hashes password using security utilities
- Creates and persists user entity

**Design Pattern:**
- Service receives repository via dependency injection
- No direct database access (goes through repository)
- Pure business logic, no HTTP concerns

---

### 6. **API Layer** (`app/api/`)

#### `users.py`
FastAPI router handling HTTP requests for user operations.

**Responsibilities:**
- Defines REST endpoints
- Handles HTTP request/response cycle
- Converts HTTP exceptions to appropriate status codes
- Manages dependency injection for database sessions

**Endpoints:**

- `POST /users`: Create a new user
  - Accepts `UserCreate` schema
  - Returns `UserOut` schema
  - Returns 400 for duplicate emails
  - Returns 201 for successful creation

**Dependency Injection Flow:**
1. FastAPI injects `AsyncSession` via `get_db()` dependency
2. Session is passed to `UserRepository`
3. Repository is passed to `UserService`
4. Service executes business logic
5. Session is automatically closed after request

**Error Handling:**
- Business exceptions (`ValueError`) are caught and converted to HTTP 400
- Database errors bubble up as 500 (can be enhanced with custom handlers)

---

### 7. **Application Entry Point** (`app/main.py`)

#### FastAPI Application Configuration

**Responsibilities:**
- Initializes FastAPI application instance
- Configures lifespan events for database initialization
- Registers API routers
- Sets up application lifecycle

**Lifespan Events:**
- **Startup**: Creates all database tables using SQLAlchemy metadata
- **Shutdown**: (Implicit) Closes database connections

**Router Registration:**
- Includes user router with `/users` prefix
- Tags endpoints for OpenAPI documentation

**Access Points:**
- API: `http://localhost:8000`
- Interactive Docs: `http://localhost:8000/docs` (Swagger UI)
- Alternative Docs: `http://localhost:8000/redoc` (ReDoc)

---

## Data Flow

```
HTTP Request
    ↓
API Layer (users.py)
    ↓ [Validates request with Pydantic]
Service Layer (user_service.py)
    ↓ [Business logic, password hashing]
Repository Layer (user_repository.py)
    ↓ [Database operations]
Database (PostgreSQL)
    ↓
Repository returns User model
    ↓
Service returns User model
    ↓
API Layer converts to UserOut schema
    ↓
HTTP Response (JSON)
```

## Technology Stack

- **FastAPI**: Modern, fast web framework for building APIs
- **SQLAlchemy 2.0**: Async ORM with type hints
- **Pydantic**: Data validation and settings management
- **asyncpg**: High-performance async PostgreSQL driver
- **passlib**: Password hashing library (bcrypt)
- **Uvicorn**: ASGI server for production deployment

## Setup Instructions

### Prerequisites

- Python 3.12+
- PostgreSQL 12+
- Virtual environment (recommended)

### Installation

1. **Clone the repository** (if applicable)

2. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure database:**
   - Ensure PostgreSQL is running
   - Update `DATABASE_URL` in `app/core/database.py` if needed
   - Default: `postgresql+asyncpg://postgres:postgres@localhost:5432/level0`

5. **Run the application:**
   ```bash
   make run
   # Or directly: fastapi dev app/main.py
   ```

6. **Access the API:**
   - API: http://localhost:8000
   - Interactive docs: http://localhost:8000/docs

## API Usage

### Create User

```bash
curl -X POST "http://localhost:8000/users" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com"
}
```

## Security Considerations

### Implemented

- ✅ Password hashing with bcrypt
- ✅ Password exclusion from API responses
- ✅ Email validation via Pydantic
- ✅ SQL injection protection (SQLAlchemy parameterized queries)

### Recommended Enhancements

- [ ] JWT token-based authentication
- [ ] Password strength validation
- [ ] Rate limiting for registration endpoints
- [ ] HTTPS enforcement in production
- [ ] Environment variable management (e.g., `python-dotenv`)
- [ ] Database connection pooling configuration
- [ ] Input sanitization and validation
- [ ] CORS configuration
- [ ] Request logging and monitoring

## Testing Strategy

While not currently implemented, recommended testing approach:

1. **Unit Tests**: Test service layer logic in isolation
2. **Integration Tests**: Test repository with test database
3. **API Tests**: Test endpoints with TestClient
4. **Mocking**: Mock repository in service tests

## Development Workflow

### Running the Application

```bash
make run
```

This starts the development server with auto-reload enabled.

### Code Quality

Consider adding:
- `black` for code formatting
- `ruff` or `flake8` for linting
- `mypy` for type checking
- `pytest` for testing

## Future Enhancements

1. **Authentication**: JWT token generation and validation
2. **Authorization**: Role-based access control (RBAC)
3. **User Management**: Update, delete, list users
4. **Email Verification**: Send verification emails
5. **Password Reset**: Forgot password flow
6. **Rate Limiting**: Prevent abuse
7. **Logging**: Structured logging with correlation IDs
8. **Monitoring**: Health checks, metrics, tracing
9. **Migrations**: Alembic for database versioning
10. **Configuration**: Environment-based config management

## Architecture Benefits

1. **Maintainability**: Clear separation makes code easy to understand and modify
2. **Testability**: Each layer can be tested independently
3. **Scalability**: Easy to add new features without affecting existing code
4. **Flexibility**: Can swap implementations (e.g., different database) without changing business logic
5. **Team Collaboration**: Different developers can work on different layers simultaneously

## License

[Specify your license here]

---

**Built with FastAPI and modern Python best practices.**

