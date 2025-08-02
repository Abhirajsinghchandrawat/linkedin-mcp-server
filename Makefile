# LinkedIn MCP Server Makefile

.PHONY: help install test run clean docker-build docker-run docker-stop lint format

# Default target
help:
	@echo "LinkedIn MCP Server - Available Commands:"
	@echo ""
	@echo "Development:"
	@echo "  install     - Install dependencies"
	@echo "  test        - Run tests"
	@echo "  run         - Run the server"
	@echo "  demo        - Run quick demo"
	@echo "  lint        - Run linting"
	@echo "  format      - Format code"
	@echo ""
	@echo "Docker:"
	@echo "  docker-build - Build Docker image"
	@echo "  docker-run   - Run Docker container"
	@echo "  docker-stop  - Stop Docker container"
	@echo ""
	@echo "Utilities:"
	@echo "  clean       - Clean up generated files"
	@echo "  help        - Show this help"

# Development commands
install:
	@echo "Installing dependencies..."
	pip install -r requirements.txt
	pip install -e .

test:
	@echo "Running tests..."
	python -m pytest test_linkedin_mcp.py -v

run:
	@echo "Starting LinkedIn MCP Server..."
	python linkedin_mcp_server.py

demo:
	@echo "Running quick demo..."
	python quick_start.py

lint:
	@echo "Running linting..."
	flake8 *.py
	pylint *.py

format:
	@echo "Formatting code..."
	black *.py
	isort *.py

# Docker commands
docker-build:
	@echo "Building Docker image..."
	docker build -t linkedin-mcp-server .

docker-run:
	@echo "Running Docker container..."
	docker-compose up -d

docker-stop:
	@echo "Stopping Docker container..."
	docker-compose down

# Utility commands
clean:
	@echo "Cleaning up..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/
	rm -rf dist/
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/

# Development setup
setup-dev: install
	@echo "Setting up development environment..."
	mkdir -p logs screenshots temp
	@echo "Development environment ready!"

# Production setup
setup-prod: install
	@echo "Setting up production environment..."
	mkdir -p logs screenshots
	@echo "Production environment ready!"

# Run all tests with coverage
test-coverage:
	@echo "Running tests with coverage..."
	python -m pytest test_linkedin_mcp.py --cov=. --cov-report=html --cov-report=term

# Security check
security-check:
	@echo "Running security checks..."
	bandit -r .
	safety check

# Performance test
perf-test:
	@echo "Running performance tests..."
	python -m pytest test_linkedin_mcp.py -k "test_performance" -v

# Documentation
docs:
	@echo "Generating documentation..."
	pydoc-markdown

# Release
release:
	@echo "Creating release..."
	python setup.py sdist bdist_wheel
	twine upload dist/*

# Quick start for new users
quick-start: setup-dev
	@echo "Quick start completed!"
	@echo "Run 'make demo' to see the demo"
	@echo "Run 'make run' to start the server" 