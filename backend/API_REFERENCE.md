# API Reference Quick Card

## Authentication Endpoints (`/api/v1/auth`)

### Register User
```
POST /api/v1/auth/register
Content-Type: application/json

Request:
{
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "password": "SecurePass123"
}

Response: 201 Created
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "is_verified": true,
  "roles": [{"id": 2, "name": "user", ...}],
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### Login
```
POST /api/v1/auth/login
Content-Type: application/json

Request:
{
  "username": "john_doe",
  "password": "SecurePass123"
}

Response: 200 OK
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {...}
}
```

### Refresh Token
```
POST /api/v1/auth/refresh
Content-Type: application/json

Request:
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}

Response: 200 OK
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### Get Current User
```
GET /api/v1/auth/me
Authorization: Bearer {access_token}

Response: 200 OK
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "is_verified": true,
  "roles": [...],
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

## User Endpoints (`/api/v1/users`)

### List All Users (Admin Only)
```
GET /api/v1/users?skip=0&limit=100
Authorization: Bearer {admin_token}

Response: 200 OK
[
  {"id": 1, "username": "admin", ...},
  {"id": 2, "username": "user", ...}
]
```

### Get User by ID
```
GET /api/v1/users/{user_id}
Authorization: Bearer {token}

Response: 200 OK
{...user object...}
```

### Update User
```
PATCH /api/v1/users/{user_id}
Authorization: Bearer {token}
Content-Type: application/json

Request:
{
  "email": "newemail@example.com",
  "full_name": "Updated Name",
  "username": "newusername"  // optional
}

Response: 200 OK
{...updated user object...}
```

### Delete User (Admin Only)
```
DELETE /api/v1/users/{user_id}
Authorization: Bearer {admin_token}

Response: 200 OK
{
  "message": "User deleted successfully"
}
```

### Get User's Roles
```
GET /api/v1/users/{user_id}/roles
Authorization: Bearer {token}

Response: 200 OK
[
  {"id": 1, "name": "admin", "description": "...", ...},
  {"id": 2, "name": "user", "description": "...", ...}
]
```

### Assign Role to User (Admin Only)
```
POST /api/v1/users/{user_id}/roles/{role_id}
Authorization: Bearer {admin_token}

Response: 200 OK
{...user with updated roles...}
```

### Remove Role from User (Admin Only)
```
DELETE /api/v1/users/{user_id}/roles/{role_id}
Authorization: Bearer {admin_token}

Response: 200 OK
{...user with updated roles...}
```

## Role Endpoints (`/api/v1/roles`)

### List All Roles (Admin Only)
```
GET /api/v1/roles?skip=0&limit=100
Authorization: Bearer {admin_token}

Response: 200 OK
[
  {"id": 1, "name": "admin", ...},
  {"id": 2, "name": "user", ...},
  {"id": 3, "name": "moderator", ...}
]
```

### Get Role by ID (Admin Only)
```
GET /api/v1/roles/{role_id}
Authorization: Bearer {admin_token}

Response: 200 OK
{
  "id": 1,
  "name": "admin",
  "description": "Administrator with full access",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### Create Role (Admin Only)
```
POST /api/v1/roles
Authorization: Bearer {admin_token}
Content-Type: application/json

Request:
{
  "name": "editor",
  "description": "Can edit content",
  "is_active": true
}

Response: 201 Created
{...role object...}
```

### Update Role (Admin Only, Cannot modify built-in roles)
```
PATCH /api/v1/roles/{role_id}
Authorization: Bearer {admin_token}
Content-Type: application/json

Request:
{
  "description": "Updated description",
  "is_active": true,
  "name": "new_name"  // optional, cannot change built-in roles
}

Response: 200 OK
{...updated role object...}
```

### Delete Role (Admin Only, Cannot delete built-in roles)
```
DELETE /api/v1/roles/{role_id}
Authorization: Bearer {admin_token}

Response: 200 OK
{
  "message": "Role deleted successfully"
}
```

## Health Check Endpoints

### Application Health
```
GET /health

Response: 200 OK
{
  "status": "healthy",
  "service": "FastAPI Production App",
  "version": "1.0.0"
}
```

### Root Endpoint
```
GET /

Response: 200 OK
{
  "message": "Welcome to FastAPI Production App",
  "api_docs": "/api/docs",
  "api_version": "/api/v1"
}
```

## HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK - Request successful |
| 201 | Created - Resource created |
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Missing/invalid token |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Resource doesn't exist |
| 500 | Internal Server Error |

## Authentication

All protected endpoints require:
```
Authorization: Bearer {access_token}
```

Token obtained from `/api/v1/auth/login`

## Query Parameters

### Pagination
```
GET /api/v1/users?skip=0&limit=100
```
- `skip`: Number of items to skip (default: 0)
- `limit`: Maximum items to return (default: 100)

## Error Response Format

```json
{
  "detail": "Error message explaining what went wrong"
}
```

## Built-in Roles

- **admin**: Full system access, can manage users and roles
- **user**: Regular user, can only access own data
- **moderator**: Elevated permissions, can moderate content

## Common cURL Examples

### Register
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"user1","email":"user1@test.com","password":"pass123","full_name":"User One"}'
```

### Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### List Users (with token)
```bash
curl http://localhost:8000/api/v1/users \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get Current User
```bash
curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Create Role
```bash
curl -X POST http://localhost:8000/api/v1/roles \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"editor","description":"Can edit","is_active":true}'
```

## Web Documentation

Interactive API documentation available at:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **OpenAPI JSON**: http://localhost:8000/api/openapi.json

## Rate Limiting (Future)

Currently no rate limiting. Implement using `slowapi` package:

```bash
pip install slowapi
```

Then wrap endpoints with rate limits.

## Useful Tips

1. **Token Format**: Tokens expire after time specified in `.env`
2. **Refresh Token**: Use to get new access_token without logging in
3. **Role Checking**: User can call endpoints if they have required role
4. **Built-in Roles**: Cannot modify or delete admin, user, moderator roles
5. **Email Validation**: Must be valid email format
6. **Password**: Minimum 8 characters
7. **Username**: Minimum 3 characters, must be unique
