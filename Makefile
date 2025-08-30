.PHONY: help dev build up down logs clean test migrate

# Default target
help:
	@echo "Available commands:"
	@echo "  dev      - Start development environment"
	@echo "  build    - Build all Docker images"
	@echo "  up       - Start all services"
	@echo "  down     - Stop all services"
	@echo "  logs     - Show logs from all services"
	@echo "  clean    - Remove all containers, volumes, and images"
	@echo "  test     - Run tests"
	@echo "  migrate  - Run database migrations"

# Development environment
dev:
	@echo "Starting development environment..."
	docker-compose up --build -d db
	@echo "Waiting for database to be ready..."
	@sleep 10
	cd server && alembic upgrade head
	@echo "Starting API server..."
	cd server && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
	@echo "Starting frontend..."
	cd client && npm run dev

# Build all images
build:
	@echo "Building Docker images..."
	docker-compose build

# Start all services
up:
	@echo "Starting all services..."
	docker-compose up -d
	@echo "Waiting for services to be ready..."
	@sleep 15
	@echo "Running database migrations..."
	docker-compose exec api alembic upgrade head
	@echo "Services are ready!"
	@echo "Frontend: http://localhost:5173"
	@echo "API: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"

# Stop all services
down:
	@echo "Stopping all services..."
	docker-compose down

# Show logs
logs:
	docker-compose logs -f

# Clean everything
clean:
	@echo "Cleaning up..."
	docker-compose down -v --remove-orphans
	docker system prune -f
	@echo "Cleanup complete!"

# Run tests
test:
	@echo "Running backend tests..."
	cd server && python -m pytest tests/ -v
	@echo "Running frontend tests..."
	cd client && npm test

# Run migrations
migrate:
	@echo "Running database migrations..."
	docker-compose exec api alembic upgrade head

# Create new migration
migration:
	@echo "Creating new migration..."
	cd server && alembic revision --autogenerate -m "$(name)"

# Install dependencies
install:
	@echo "Installing backend dependencies..."
	cd server && pip install -e .
	@echo "Installing frontend dependencies..."
	cd client && npm install

# Format code
format:
	@echo "Formatting backend code..."
	cd server && black app/ tests/
	@echo "Formatting frontend code..."
	cd client && npm run format

# Lint code
lint:
	@echo "Linting backend code..."
	cd server && ruff check app/ tests/
	@echo "Linting frontend code..."
	cd client && npm run lint

# Type check
typecheck:
	@echo "Type checking backend..."
	cd server && mypy app/
	@echo "Type checking frontend..."
	cd client && npm run typecheck
