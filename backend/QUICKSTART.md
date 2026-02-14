# Quick Start Guide

## 🚀 30-Second Setup (Docker)

```bash
cd backend

# Start all services with Docker
docker-compose up --build

# In another terminal, initialize the database
docker exec fastapi_app python -m app.init_db

# API will be available at: http://localhost:8000
# Swagger docs: http://localhost:8000/api/docs
```

**Default Admin Credentials:**
- Username: `admin`
- Password: `admin123`
- ⚠️ Change these immediately in production!

## 📋 What You Get

✅ Production-ready FastAPI application  
✅ JWT authentication with refresh tokens  
✅ Role-based access control (Admin, User, Moderator)  
✅ PostgreSQL database with SQLAlchemy ORM  
✅ User management (registration, login, profile)  
✅ Role management  
✅ Complete API documentation  
✅ Docker containerization  
✅ Unit tests  

## 🔑 Key Features

### 1. Authentication
```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"user1","email":"user1@test.com","password":"pass123","full_name":"User One"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Get User Info
curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 2. User Management
```bash
# List all users (admin only)
curl http://localhost:8000/api/v1/users \
  -H "Authorization: Bearer ADMIN_TOKEN"

# Get specific user
curl http://localhost:8000/api/v1/users/1 \
  -H "Authorization: Bearer TOKEN"

# Update user
curl -X PATCH http://localhost:8000/api/v1/users/1 \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Updated Name"}'

# Delete user (admin only)
curl -X DELETE http://localhost:8000/api/v1/users/2 \
  -H "Authorization: Bearer ADMIN_TOKEN"
```

### 3. Role Management
```bash
# List all roles (admin only)
curl http://localhost:8000/api/v1/roles \
  -H "Authorization: Bearer ADMIN_TOKEN"

# Create role (admin only)
curl -X POST http://localhost:8000/api/v1/roles \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"editor","description":"Can edit content","is_active":true}'

# Assign role to user
curl -X POST http://localhost:8000/api/v1/users/1/roles/3 \
  -H "Authorization: Bearer ADMIN_TOKEN"

# Remove role from user
curl -X DELETE http://localhost:8000/api/v1/users/1/roles/3 \
  -H "Authorization: Bearer ADMIN_TOKEN"
```

## 📂 Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── auth.py       # Login, register, refresh
│   │       │   ├── users.py      # User management
│   │       │   └── roles.py      # Role management
│   │       └── api.py            # Router configuration
│   ├── config.py                 # Settings & configuration
│   ├── database.py               # Database setup
│   ├── models.py                 # SQLAlchemy models
│   ├── schemas.py                # Pydantic schemas
│   ├── security.py               # JWT & password utilities
│   ├── dependencies.py           # Auth dependencies
│   └── init_db.py                # Database initialization
├── tests/
│   ├── test_auth.py              # Authentication tests
│   └── conftest.py               # Test configuration
├── main.py                        # FastAPI application
├── requirements.txt               # Python dependencies
├── docker-compose.yml             # Docker setup
├── Dockerfile                     # Container image
├── .env                           # Environment variables
├── .env.example                   # Environment template
└── Readme.md                      # This documentation
```

## 🔧 Configuration

Edit `.env` to customize:

```env
# Security
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Database
DATABASE_URL=postgresql://user:password@host:5432/dbname

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000"]
```

## 🧪 Testing

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run all tests
pytest

# Run specific test file
pytest tests/test_auth.py -v

# Run with coverage
pytest --cov=app --cov-report=html
```

## 📚 API Documentation

After starting the server:

- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **OpenAPI Schema**: http://localhost:8000/api/openapi.json

## 🛑 Common Issues

### Port Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or use different port
docker-compose up -p 9000:8000
```

### Database Connection Failed
```bash
# Check if PostgreSQL is running
docker-compose ps

# View logs
docker-compose logs postgres-db

# Restart database
docker-compose restart postgres-db
```

### Reset Everything
```bash
# Remove containers and volumes
docker-compose down -v

# Rebuild and start
docker-compose up --build
```

## 📖 Detailed Documentation

- **[Readme.md](Readme.md)** - Complete API documentation
- **[FEATURES.md](FEATURES.md)** - Feature list and comparison
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Production deployment guide

## 🚀 Next Steps

1. ✅ Start the application (Docker Compose)
2. ✅ Access API docs at http://localhost:8000/api/docs
3. ✅ Register a new user
4. ✅ Login to get tokens
5. ✅ Explore the API endpoints
6. ✅ Review the code structure
7. ✅ Customize for your needs
8. ✅ Deploy to production (see DEPLOYMENT.md)

## 💡 Tips

- **Frontend Integration**: The API is CORS-configured for localhost:3000. Your React app can call it directly.
- **Database Admin**: Connect with `docker exec -it fastapi_postgres_db psql -U postgres -d fastapi_db`
- **Container Shell**: `docker exec -it fastapi_app bash`
- **Change Admin Password**: Login to `/api/docs`, update user via API
- **Development Mode**: Set `DB_ECHO=True` in `.env` to see SQL queries

## 🆘 Need Help?

1. Check `/api/docs` for interactive API documentation
2. Review [Readme.md](Readme.md) for detailed endpoints
3. See [DEPLOYMENT.md](DEPLOYMENT.md) for production setup
4. Check logs: `docker-compose logs -f fastapi_app`
5. Review test cases in `tests/` for usage examples

---

**Happy coding! 🎉**
