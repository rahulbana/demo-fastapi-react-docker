# PostgreSQL + FastAPI Docker Setup

This setup provides a PostgreSQL database and FastAPI application both running in Docker containers.

## Quick Start (Docker)

### Run everything with Docker Compose

```bash
# Build and start both containers
docker-compose up --build -d

# Check if containers are running
docker-compose ps

# View logs
docker-compose logs -f
```

The API will be available at: http://localhost:8000

API documentation (Swagger UI): http://localhost:8000/docs

PostgreSQL is available at: localhost:5433

### Stop everything

```bash
docker-compose down
```

## Alternative: Run FastAPI Locally (PostgreSQL in Docker)

If you prefer to run FastAPI locally while keeping PostgreSQL in Docker:

### 1. Start only PostgreSQL

```bash
docker-compose up postgres -d
```

### 2. Set up Python environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Run the FastAPI application locally

```bash
uvicorn main:app --reload
```

**Note:** When running locally, the API uses `localhost:5433` to connect to PostgreSQL (as configured in `.env`).

## API Endpoints

- `GET /` - Health check
- `GET /users` - Get all users
- `GET /users/{user_id}` - Get a specific user
- `POST /users` - Create a new user
- `DELETE /users/{user_id}` - Delete a user

### Example API Usage

**Create a user:**
```bash
curl -X POST "http://localhost:8000/users" \
  -H "Content-Type: application/json" \
  -d '{"name": "John Doe", "email": "john@example.com"}'
```

**Get all users:**
```bash
curl "http://localhost:8000/users"
```

## PostgreSQL Setup

## Docker Commands

**Rebuild containers:**
```bash
docker-compose up --build -d
```

**View FastAPI logs:**
```bash
docker-compose logs -f fastapi
```

**View PostgreSQL logs:**
```bash
docker-compose logs -f postgres
```

**Restart a specific service:**
```bash
docker-compose restart fastapi
```

**Execute commands in FastAPI container:**
```bash
docker exec -it fastapi_app bash
```

**Stop and remove everything (including volumes):**
```bash
docker-compose down -v
```

## PostgreSQL Commands

1. **Start the database:**
   ```bash
   docker-compose up -d
   ```

2. **Check if it's running:**
   ```bash
   docker-compose ps
   ```

3. **Connect to the database:**
   ```bash
   docker exec -it postgres_db psql -U postgres -d mydb
   ```

## Configuration

The default configuration uses:
- **Username:** postgres
- **Password:** postgres
- **Database:** mydb
- **Port:** 5433

To change these values, edit the `docker-compose.yml` file or create a `.env` file based on `.env.example`.

## Useful Commands

**Stop the database:**
```bash
docker-compose down
```

**Stop and remove data (WARNING: deletes all data):**
```bash
docker-compose down -v
```

**View logs:**
```bash
docker-compose logs -f postgres
```

**Backup database:**
```bash
docker exec postgres_db pg_dump -U postgres mydb > backup.sql
```

**Restore database:**
```bash
docker exec -i postgres_db psql -U postgres mydb < backup.sql
```

## Connect from applications

Use these connection details in your applications:
- **Host:** localhost (or your server IP)
- **Port:** 5433
- **Database:** mydb
- **Username:** postgres
- **Password:** postgres

**Connection string example:**
```
postgresql://postgres:postgres@localhost:5433/mydb
```

## Data persistence

Database data is stored in a Docker volume named `postgres_data`. This ensures your data persists even if you stop or remove the container.