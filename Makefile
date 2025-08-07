# Makefile para Todo App - Challenge Técnico Crehana
.PHONY: help install dev test lint format clean docker docker-down docker-logs coverage

# Variables
PYTHON = python3
VENV = venv
DOCKER_COMPOSE = docker-compose

# Comando por defecto
help: ## Mostrar ayuda de comandos disponibles
	@echo "Comandos disponibles:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Setup del proyecto
install: ## Instalar dependencias en venv
	$(PYTHON) -m venv $(VENV)
	./$(VENV)/bin/pip install --upgrade pip
	./$(VENV)/bin/pip install -r requirements.txt

install-dev: install ## Instalar dependencias + herramientas de desarrollo
	./$(VENV)/bin/pip install pre-commit
	./$(VENV)/bin/pre-commit install

# Desarrollo local
dev: ## Ejecutar aplicación en modo desarrollo
	./$(VENV)/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Testing
test: ## Ejecutar todos los tests
	./$(VENV)/bin/pytest -v

test-cov: ## Ejecutar tests con coverage
	./$(VENV)/bin/pytest --cov=app --cov-report=term-missing --cov-report=html

test-api: ## Ejecutar solo tests de API
	./$(VENV)/bin/pytest tests/api/ -v

test-services: ## Ejecutar solo tests de services
	./$(VENV)/bin/pytest tests/services/ -v

# Linting y formateo
lint: ## Ejecutar linting con ruff y flake8
	./$(VENV)/bin/ruff check . --fix
	./$(VENV)/bin/flake8 app/ tests/

format: ## Formatear código con black
	./$(VENV)/bin/black app/ tests/

format-check: ## Verificar formato sin cambios
	./$(VENV)/bin/black --check app/ tests/

quality: lint format ## Ejecutar linting + formateo

# Docker
docker: ## Construir y ejecutar con Docker
	$(DOCKER_COMPOSE) up --build

docker-build: ## Solo construir imagen Docker
	$(DOCKER_COMPOSE) build

docker-up: ## Ejecutar servicios Docker (sin rebuild)
	$(DOCKER_COMPOSE) up -d

docker-down: ## Parar servicios Docker
	$(DOCKER_COMPOSE) down

docker-logs: ## Ver logs de Docker
	$(DOCKER_COMPOSE) logs -f app

docker-test: ## Ejecutar tests en container
	$(DOCKER_COMPOSE) exec app pytest --cov=app --cov-report=term-missing

# Servicios específicos
mailhog: ## Ver emails en MailHog
	@echo "📧 MailHog disponible en: http://localhost:8025"
	@echo "📊 API docs disponible en: http://localhost:8000/docs"

db-shell: ## Conectar a PostgreSQL shell
	$(DOCKER_COMPOSE) exec db psql -U todo_user -d todo_db

# Limpieza
clean: ## Limpiar archivos temporales
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	rm -rf htmlcov/
	rm -rf .coverage

clean-docker: ## Limpiar contenedores e imágenes Docker
	$(DOCKER_COMPOSE) down --volumes --remove-orphans
	docker system prune -f

# Coverage
coverage: test-cov ## Alias para test-cov
	@echo "📊 Coverage report generado en htmlcov/index.html"

coverage-open: coverage ## Abrir reporte de coverage en browser
	python -m webbrowser htmlcov/index.html

# Verificación completa
check: quality test ## Ejecutar quality + tests (verificación completa)
	@echo "✅ Proyecto verificado: linting + tests pasando"

# Demo completa
demo: docker ## Ejecutar demo completa con Docker
	@echo ""
	@echo "🚀 Demo completa ejecutándose:"
	@echo "📱 API: http://localhost:8000"
	@echo "📖 Docs: http://localhost:8000/docs"
	@echo "📧 MailHog: http://localhost:8025"
	@echo "🔍 PgAdmin: http://localhost:5050 (admin@todo-app.com / admin123)"
	@echo ""
	@echo "Para parar: make docker-down"

# Status del proyecto
status: ## Mostrar status del proyecto
	@echo "📊 Status del Proyecto Todo App"
	@echo "================================"
	@echo "🐍 Python: $(shell python3 --version)"
	@echo "📦 Venv: $(shell [ -d $(VENV) ] && echo '✅ Instalado' || echo '❌ No instalado')"
	@echo "🐳 Docker: $(shell docker --version 2>/dev/null || echo '❌ No instalado')"
	@echo "📋 Tests: $(shell [ -f pytest.ini ] && echo '✅ Configurado' || echo '❌ No configurado')"
	@echo "🎯 Coverage: $(shell [ -f .coverage ] && echo '✅ Disponible' || echo '❌ Ejecutar tests')"