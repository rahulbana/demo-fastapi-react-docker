# Production-Level FastAPI Application

A modern, production-ready FastAPI application with:
- 🔐 **JWT-based Authentication** - Secure token-based authentication
- 👥 **Role-Based Access Control (RBAC)** - Fine-grained permission management
- 🗄️ **PostgreSQL Database** - Reliable relational database with SQLAlchemy ORM
- 📦 **Docker Containerization** - Easy deployment and scalability
- 🧪 **Comprehensive Testing** - Unit and integration tests
- 📚 **API Documentation** - Auto-generated Swagger/OpenAPI docs

## Architecture Overview

```
app/
├── api/
│   └── v1/
│       ├── endpoints/
│       │   ├── auth.py      # Authentication endpoints (login, register, refresh)
│       │   ├── users.py     # User management (CRUD, role assignment)
│       │   └── roles.py     # Role management
│       └── api.py
├── config.py                # Configuration and environment variables
├── database.py              # SQLAlchemy setup and session management
├── models.py                # Database models (User, Role, relationships)
├── schemas.py               # Pydantic request/response schemas
├── security.py              # JWT tokens and password hashing
├── dependencies.py          # Dependency injection for auth/authz
└── init_db.py               # Database initialization script
```

## Prerequisites

- Python 3.11+
- PostgreSQL 12+ (Docker optional)
- Docker & Docker Compose (for containerized setup)

## Quick Start (Docker)

### Run Everything with Docker Compose

```bash
# Clone/navigate to backend directory
cd backend

# Build and start all services
docker-compose up --build

# In another terminal, initialize the database
docker exec fastapi_app python -m app.init_db
```

The services will be available at:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/docs
- **PostgreSQL**: localhost:5432

Default credentials:
- **Admin Username**: admin
- **Admin Password**: admin123
- **Database**: fastapi_db

### Stop Services

```bash
docker-compose down

# Stop and remove all data
docker-compose down -v
```

## Local Development Setup

### 1. Create Virtual Environment

```bash
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Up Environment Variables

```bash
cp .env.example .env
# Edit .env and update DATABASE_URL to point to your PostgreSQL instance
```

### 4. Start PostgreSQL (Docker)

If PostgreSQL is not running locally:

```bash
docker-compose up postgres-db -d
```

### 5. Initialize Database

```bash
python -m app.init_db
```

### 6. Run FastAPI Dev Server

```bash
uvicorn main:app --reload
```

The server will start at http://localhost:8000

## API Endpoints

### Authentication (`/api/v1/auth`)

#### Register New User
```bash
POST /api/v1/auth/register
Content-Type: application/json

{
  "username": "newuser",
  "email": "user@example.com",
  "full_name": "New User",
  "password": "securepassword123"
}

Response: 201 Created
{
  "id": 1,
  "username": "newuser",
  "email": "user@example.com",
  "full_name": "New User",
  "is_active": true,
  "is_verified": true,
  "roles": [
    {"id": 2, "name": "user", "description": "Regular user", ...}
  ],
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

#### Login
```bash
POST /api/v1/auth/login
Content-Type: application/json

{
  "username": "admin",
  "password": "admin123"
}

Response: 200 OK
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "token_type": "bearer",
  "user": {...}
}
```

#### Refresh Token
```bash
POST /api/v1/auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJhbGc..."
}

Response: 200 OK
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### Get Current User Info
```bash
GET /api/v1/auth/me
Authorization: Bearer <access_token>

Response: 200 OK
{
  "id": 1,
  "username": "admin",
  "email": "admin@example.com",
  "full_name": "Administrator",
  "roles": [...],
  ...
}
```

### Users (`/api/v1/users`)

#### List All Users (Admin Only)
```bash
GET /api/v1/users?skip=0&limit=100
Authorization: Bearer <admin_token>

Response: 200 OK
[...]
```

#### Get User by ID
```bash
GET /api/v1/users/{user_id}
Authorization: Bearer <token>
```

#### Update User
```bash
PATCH /api/v1/users/{user_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "email": "newemail@example.com",
  "full_name": "Updated Name"
}
```

#### Delete User (Admin Only)
```bash
DELETE /api/v1/users/{user_id}
Authorization: Bearer <admin_token>
```

#### Assign Role to User (Admin Only)
```bash
POST /api/v1/users/{user_id}/roles/{role_id}
Authorization: Bearer <admin_token>
```

#### Remove Role from User (Admin Only)
```bash
DELETE /api/v1/users/{user_id}/roles/{role_id}
Authorization: Bearer <admin_token>
```

#### Get User's Roles
```bash
GET /api/v1/users/{user_id}/roles
Authorization: Bearer <token>
```

### Roles (`/api/v1/roles`)

#### List All Roles (Admin Only)
```bash
GET /api/v1/roles?skip=0&limit=100
Authorization: Bearer <admin_token>
```

#### Get Role by ID (Admin Only)
```bash
GET /api/v1/roles/{role_id}
Authorization: Bearer <admin_token>
```

#### Create Role (Admin Only)
```bash
POST /api/v1/roles
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "name": "editor",
  "description": "Can edit content",
  "is_active": true
}
```

#### Update Role (Admin Only, Cannot modify built-in roles)
```bash
PATCH /api/v1/roles/{role_id}
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "description": "Updated description",
  "is_active": true
}
```

#### Delete Role (Admin Only, Cannot delete built-in roles)
```bash
DELETE /api/v1/roles/{role_id}
Authorization: Bearer <admin_token>
```

## Authentication & Authorization

### JWT Tokens

The application uses **OAuth2 with Password Bearer** and **JWT** tokens:

- **Access Token**: Short-lived token (default: 30 minutes) for API requests
- **Refresh Token**: Long-lived token (default: 7 days) for obtaining new access tokens

### Usage in Requests

Include the access token in the `Authorization` header:

```bash
curl -H "Authorization: Bearer <your_access_token>" http://localhost:8000/api/v1/users
```

### Role-Based Access Control (RBAC)

Built-in roles:
- **admin** - Full system access
- **user** - Regular user access
- **moderator** - Elevated permissions

Check user roles:
```python
# In code
if current_user.has_role("admin"):
    # Admin-only operations

# Multiple roles
if current_user.has_any_role(["admin", "moderator"]):
    # Admin or moderator operations
```

## Database Models

### User Model
- **id**: Primary key
- **username**: Unique username (required)
- **email**: Unique email (required)
- **full_name**: User's full name (optional)
- **hashed_password**: Bcrypt hashed password
- **is_active**: Account status
- **is_verified**: Email verification status
- **roles**: Many-to-many relationship with Role
- **created_at**, **updated_at**: Timestamps

### Role Model
- **id**: Primary key
- **name**: Unique role name
- **description**: Role description
- **is_active**: Role status
- **users**: Many-to-many relationship with User
- **created_at**, **updated_at**: Timestamps

## Security Best Practices

### Production Deployment Checklist

1. **Change SECRET_KEY**
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```
   Update `SECRET_KEY` in `.env`

2. **Update Database Credentials**
   ```bash
   # Use strong passwords
   DATABASE_URL=postgresql://user:strong_password@host:5432/fastapi_db
   ```

3. **Enable HTTPS**
   - Use a reverse proxy (Nginx, Caddy)
   - Obtain SSL certificate (Let's Encrypt)

4. **Configure CORS** (`.env`)
   ```
   BACKEND_CORS_ORIGINS=["https://yourdomain.com"]
   ```

5. **Environment Variables**
   - Never commit `.env` to version control
   - Use secrets management (AWS Secrets Manager, HashiCorp Vault)

6. **Database**
   - Regular backups
   - Use strong passwords
   - Run on private network in production

7. **API Rate Limiting**
   - Implement rate limiting for auth endpoints
   - Use libraries like `slowapi`

8. **Logging & Monitoring**
   - Enable request logging
   - Monitor failed login attempts
   - Set up alerts for errors

## Configuration

Environment variables in `.env`:

```env
# Application
PROJECT_NAME=FastAPI Production App
VERSION=1.0.0

# Security (CHANGE IN PRODUCTION!)
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/fastapi_db
DB_ECHO=False

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000",...]

# API
API_V1_STR=/api/v1
```

## Database Operations

### Connect to PostgreSQL

```bash
# Via Docker
docker exec -it fastapi_postgres_db psql -U postgres -d fastapi_db

# Via local psql (if installed)
psql postgresql://postgres:postgres@localhost:5432/fastapi_db
```

### Common Database Commands

```sql
-- List all users
SELECT * FROM "user";

-- List all roles
SELECT * FROM role;

-- Get user with their roles
SELECT u.id, u.username, r.name as role_name 
FROM "user" u 
LEFT JOIN user_roles ur ON u.id = ur.user_id 
LEFT JOIN role r ON ur.role_id = r.id;

-- View user_roles junction table
SELECT * FROM user_roles;
```

### Backup & Restore

```bash
# Backup
docker exec fastapi_postgres_db pg_dump -U postgres fastapi_db > backup.sql

# Restore
docker exec -i fastapi_postgres_db psql -U postgres fastapi_db < backup.sql
```

## Testing

### Run Tests

```bash
# All tests
pytest

# Specific test file
pytest tests/test_auth.py -v

# With coverage
pytest --cov=app tests/
```

### Test Coverage

```bash
pytest --cov=app --cov-report=html
```

Opens `htmlcov/index.html` in browser

## Deployment

### Docker

```bash
# Build image
docker build -t fastapi-app:latest .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://..." \
  -e SECRET_KEY="..." \
  fastapi-app:latest
```

### Docker Compose

```bash
docker-compose up --build -d
```

### Cloud Platforms

- **AWS ECS**: Use `Dockerfile` with ECR
- **Google Cloud Run**: Deploy containerized app
- **Heroku**: Use `Procfile`
- **DigitalOcean App Platform**: Push to GitHub, auto-deploy
- **Render**: Deploy from GitHub with `render.yaml`

## Troubleshooting

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker-compose ps

# View logs
docker-compose logs postgres-db

# Restart database
docker-compose restart postgres-db
```

### Reset Database

```bash
# Delete volume and recreate
docker-compose down -v
docker-compose up -d

# Reinitialize
docker exec fastapi_app python -m app.init_db
```

### Verify API

```bash
# Health check
curl http://localhost:8000/health

# View API docs
curl http://localhost:8000/api/docs
```

## Performance Optimization

- **Database Indexing**: Configured on frequently queried fields
- **Connection Pooling**: SQLAlchemy manages connection pool
- **Async Operations**: Use FastAPI's async support
- **Caching**: Implement Redis for caching
- **Load Balancing**: Use reverse proxy (Nginx)

## Contributing

1. Create a feature branch
2. Make changes
3. Run tests and linting
4. Create pull request

## License

MIT

## Support

For issues or questions:
1. Check existing GitHub issues
2. Review API documentation at `/api/docs`
3. Check logs: `docker-compose logs -f fastapi-app`