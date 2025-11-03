# Social Media Management API

A FastAPI-based backend service for social media management with user authentication.

## Features

- ✅ User Sign Up with validation
- ✅ User Sign In with JWT authentication
- ✅ PostgreSQL database integration
- ✅ Password hashing with bcrypt
- ✅ JWT token-based authentication
- ✅ CORS support
- ✅ Pydantic validation

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Authentication**: JWT (JSON Web Tokens)
- **Password Hashing**: bcrypt
- **Validation**: Pydantic

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── endpoints/
│   │           └── auth.py          # Authentication endpoints
│   ├── core/
│   │   ├── config.py                # Application configuration
│   │   └── security.py              # Security utilities
│   ├── db/
│   │   └── database.py              # Database connection
│   ├── models/
│   │   └── user.py                  # SQLAlchemy models
│   ├── schemas/
│   │   └── user.py                  # Pydantic schemas
│   └── main.py                      # Application entry point
├── .env                             # Environment variables (create from .env.example)
├── .env.example                     # Environment variables template
├── requirements.txt                 # Python dependencies
└── README.md                        # This file
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8+
- PostgreSQL database
- pip (Python package manager)

### 2. Installation

1. Clone the repository and navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
- Windows:
  ```bash
  venv\Scripts\activate
  ```
- macOS/Linux:
  ```bash
  source venv/bin/activate
  ```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

### 3. Database Setup

1. Create a PostgreSQL database:
```sql
CREATE DATABASE social_media_db;
```

2. Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

3. Update the `.env` file with your database credentials:
```
DATABASE_URL=postgresql://your_username:your_password@localhost:5432/social_media_db
SECRET_KEY=your-super-secret-key-change-this
```

**Important**: Generate a secure SECRET_KEY. You can use:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 4. Initialize Database Tables

Create a file `init_db.py` in the backend directory:
```python
from app.db.database import Base, engine
from app.models.user import User

# Create all tables
Base.metadata.create_all(bind=engine)
print("Database tables created successfully!")
```

Run it:
```bash
python init_db.py
```

### 5. Run the Application

Start the development server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

## API Documentation

Once the server is running, you can access:
- **Interactive API docs (Swagger UI)**: http://localhost:8000/docs
- **Alternative API docs (ReDoc)**: http://localhost:8000/redoc

## API Endpoints

### Authentication

#### Sign Up
- **Endpoint**: `POST /api/v1/auth/signup`
- **Description**: Create a new user account
- **Request Body**:
```json
{
  "email": "user@example.com",
  "password": "password123",
  "confirmPassword": "password123",
  "name": "John Doe",
  "channelName": "John's Channel"
}
```
- **Response** (201 Created):
```json
{
  "message": "User created successfully",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "John Doe",
    "channel_name": "John's Channel",
    "is_active": true,
    "created_at": "2025-10-14T10:30:00"
  }
}
```

#### Sign In
- **Endpoint**: `POST /api/v1/auth/signin`
- **Description**: Sign in to an existing account
- **Request Body**:
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```
- **Response** (200 OK):
```json
{
  "message": "Sign in successful",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "John Doe",
    "channel_name": "John's Channel",
    "is_active": true,
    "created_at": "2025-10-14T10:30:00"
  }
}
```

### Health Check
- **Endpoint**: `GET /health`
- **Description**: Check if the API is running
- **Response**:
```json
{
  "status": "healthy"
}
```

## Validation Rules

### Sign Up
- **email**: Must be a valid email format
- **password**: Minimum 8 characters
- **confirmPassword**: Must match password
- **name**: Minimum 2 characters
- **channelName**: Minimum 2 characters

### Sign In
- **email**: Must be a valid email format
- **password**: Non-empty (minimum 1 character)

## Error Responses

The API returns standard HTTP status codes:

- `200` - Success
- `201` - Created (for signup)
- `400` - Bad Request (validation errors)
- `401` - Unauthorized (invalid credentials)
- `403` - Forbidden (account inactive)
- `500` - Internal Server Error

Error response format:
```json
{
  "detail": "Error message here"
}
```

## Security Features

1. **Password Hashing**: All passwords are hashed using bcrypt before storage
2. **JWT Tokens**: Secure token-based authentication
3. **Token Expiration**: Tokens expire after 24 hours (configurable)
4. **CORS**: Configured to allow requests from specified origins
5. **Input Validation**: All inputs are validated using Pydantic

## Development

### Adding New Endpoints

1. Create new endpoint file in `app/api/v1/endpoints/`
2. Import and include the router in `app/main.py`
3. Add corresponding models in `app/models/`
4. Add schemas in `app/schemas/`

### Database Migrations

For production use, consider using Alembic for database migrations:
```bash
pip install alembic
alembic init alembic
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| DATABASE_URL | PostgreSQL connection string | Required |
| SECRET_KEY | JWT secret key | Required |
| ALGORITHM | JWT algorithm | HS256 |
| ACCESS_TOKEN_EXPIRE_MINUTES | Token expiration time | 1440 (24h) |
| ALLOWED_ORIGINS | CORS allowed origins | localhost:3000,5173 |

## Testing

You can test the API using:
- **Swagger UI**: http://localhost:8000/docs
- **Postman**: Import the endpoints
- **cURL**: Command-line testing

Example cURL for signup:
```bash
curl -X POST "http://localhost:8000/api/v1/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "confirmPassword": "password123",
    "name": "Test User",
    "channelName": "Test Channel"
  }'
```

## License

This project is private and confidential.

## Support

For issues or questions, please contact the development team.

