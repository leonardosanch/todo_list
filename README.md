# 📋 Todo App - Challenge Técnico Backend

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)
![Tests](https://img.shields.io/badge/Tests-93%20passed-green)
![Coverage](https://img.shields.io/badge/Coverage-76%25-green)

API REST para gestión de listas de tareas con autenticación JWT, desarrollada con FastAPI y arquitectura limpia por capas.

---

## 🏗️ Características Principales

### ✅ **Funcionalidades CORE**

- **CRUD completo** de listas de tareas
- **CRUD completo** de tareas dentro de listas
- **Cambio de estado** de tareas
- **Filtros** por estado o prioridad
- **Porcentaje de completitud** automático por lista

### 🚀 **Funcionalidades BONUS**

- **Autenticación JWT** completa
- **Asignación de tareas** a usuarios
- **Notificaciones email ficticias** con MailHog
- **API de usuarios** con estadísticas

### 🛠️ **Tecnología**

- **Backend**: FastAPI + SQLAlchemy (async)
- **Base de datos**: PostgreSQL
- **Autenticación**: JWT
- **Testing**: pytest (93 tests, 76% coverage)
- **Containerización**: Docker + docker-compose
- **Linting**: flake8 + ruff + black

---

## ⚡ Quick Start

### 🐳 **Demo Rápida con Docker**

```bash
# Clonar y ejecutar
git clone <repository-url>
cd todo-app
docker-compose up --build

# URLs disponibles inmediatamente:
# 📱 API: http://localhost:8000
# 📖 Docs: http://localhost:8000/docs
# 📧 MailHog: http://localhost:8025
```

### 🎯 **Verificación Rápida**

```bash
# Health check
curl http://localhost:8000/health

# API Documentation
open http://localhost:8000/docs
```

---

## 🔧 Instalación

### 🏠 **Local Development**

#### **1. Requisitos**

- Python 3.11+
- PostgreSQL 13+
- Git

#### **2. Setup del Proyecto**

```bash
# Clonar repositorio
git clone <repository-url>
cd todo-app

# Crear y activar virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Instalar dependencias
pip install -r requirements.txt
```

#### **3. Variables de Entorno**

```bash
# Copiar archivo de ejemplo
cp .env.example .env

# Editar variables necesarias
nano .env
```

```env
# Database
DATABASE_URL=postgresql+asyncpg://todo_user:todo_password@localhost:5432/todo_db
DB_HOST=localhost
DB_PORT=5432
DB_USER=todo_user
DB_PASSWORD=todo_password
DB_NAME=todo_db

# JWT
JWT_SECRET_KEY=your-super-secret-jwt-key-change-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# Email (MailHog local)
SMTP_HOST=localhost
SMTP_PORT=1025
MAIL_FROM=noreply@todo-app.com

# App
APP_NAME=Todo App
DEBUG=True
ENVIRONMENT=development
```

#### **4. Ejecutar Aplicación**

```bash
# Opción 1: Con uvicorn directo
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Opción 2: Con Makefile
make dev

# Aplicación disponible en: http://localhost:8000
```

### 🐳 **Docker Setup (Recomendado)**

#### **1. Ejecutar Stack Completo**

```bash
# Construir y ejecutar todos los servicios
docker-compose up --build

# Ejecutar en background
docker-compose up -d --build
```

#### **2. Servicios Incluidos**

| Servicio        | Puerto | URL                   | Descripción         |
| --------------- | ------ | --------------------- | ------------------- |
| **FastAPI App** | 8000   | http://localhost:8000 | API principal       |
| **PostgreSQL**  | 5432   | localhost:5432        | Base de datos       |
| **MailHog**     | 8025   | http://localhost:8025 | Email testing       |
| **PgAdmin**     | 5050   | http://localhost:5050 | DB Admin (opcional) |

#### **3. Comandos Útiles**

```bash
# Ver logs en tiempo real
docker-compose logs -f app

# Parar servicios
docker-compose down

# Limpiar volúmenes
docker-compose down --volumes

# Reconstruir solo app
docker-compose build app
```

---

## 🧪 Testing

### 🏠 **Local Testing (Recomendado)**

#### **📊 Coverage Completo: 93 tests, 76%**

```bash
# Tests básicos
make test

# Tests con coverage detallado
make test-cov

# Tests por categorías
make test-api      # Solo tests de endpoints
make test-services # Solo tests de services

# Coverage HTML interactivo
make coverage-open
```

#### **🎯 Comandos Directos**

```bash
# Pytest directo
pytest -v

# Coverage con reporte
pytest --cov=app --cov-report=term-missing --cov-report=html

# Tests específicos
pytest tests/api/ -v
pytest tests/services/ -v
```

### 🐳 **Docker Testing**

```bash
# Tests dentro del container
docker-compose exec app pytest -v

# Coverage en Docker
docker-compose exec app pytest --cov=app --cov-report=term-missing

# Tests específicos en Docker
docker-compose exec app pytest tests/api/ -v
```

### 📊 **Coverage Reports**

```bash
# Generar reporte HTML
make coverage

# Abrir reporte en browser
make coverage-open

# Ver reporte: htmlcov/index.html
```

---

## 📱 API Testing & Usage

### 📖 **Interactive Documentation**

#### **Swagger UI (Recomendado)**

```
🌐 http://localhost:8000/docs
```

- **Interfaz completa** para testing
- **Autenticación integrada**
- **Ejemplos automáticos**
- **Try it out** en cada endpoint

#### **OpenAPI Schema**

```
🌐 http://localhost:8000/openapi.json
```

### 📬 **Postman Collection**

#### **1. Environment Setup**

Crear un Environment en Postman con:

```json
{
  "base_url": "http://localhost:8000",
  "token": ""
}
```

#### **2. Collection JSON Completa**

```json
{
  "info": {
    "name": "Todo App API",
    "description": "Challenge Técnico Backend - FastAPI",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "variable": [
    {
      "key": "base_url",
      "value": "http://localhost:8000"
    },
    {
      "key": "token",
      "value": ""
    }
  ],
  "item": [
    {
      "name": "1. Health Check",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "{{base_url}}/health",
          "host": ["{{base_url}}"],
          "path": ["health"]
        }
      }
    },
    {
      "name": "2. Register User",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"email\": \"usuario@example.com\",\n  \"nombre_usuario\": \"usuario_test\",\n  \"password\": \"password123\"\n}"
        },
        "url": {
          "raw": "{{base_url}}/api/v1/auth/register",
          "host": ["{{base_url}}"],
          "path": ["api", "v1", "auth", "register"]
        }
      }
    },
    {
      "name": "3. Login",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"email\": \"usuario@example.com\",\n  \"password\": \"password123\"\n}"
        },
        "url": {
          "raw": "{{base_url}}/api/v1/auth/login",
          "host": ["{{base_url}}"],
          "path": ["api", "v1", "auth", "login"]
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "// Auto-extract token",
              "const response = pm.response.json();",
              "if (response.access_token) {",
              "  pm.environment.set('token', response.access_token);",
              "}"
            ]
          }
        }
      ]
    },
    {
      "name": "4. Create Lista",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          },
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"nombre\": \"Mi Lista de Tareas\",\n  \"descripcion\": \"Lista para el challenge técnico\"\n}"
        },
        "url": {
          "raw": "{{base_url}}/api/v1/listas/",
          "host": ["{{base_url}}"],
          "path": ["api", "v1", "listas", ""]
        }
      }
    },
    {
      "name": "5. Create Tarea",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          },
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"titulo\": \"Completar challenge\",\n  \"descripcion\": \"Implementar API REST con FastAPI\",\n  \"estado\": \"pendiente\",\n  \"prioridad\": \"alta\",\n  \"lista_id\": 1\n}"
        },
        "url": {
          "raw": "{{base_url}}/api/v1/tareas/",
          "host": ["{{base_url}}"],
          "path": ["api", "v1", "tareas", ""]
        }
      }
    },
    {
      "name": "6. Get Tareas by Lista",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": {
          "raw": "{{base_url}}/api/v1/tareas/lista/1?estado=pendiente&prioridad=alta",
          "host": ["{{base_url}}"],
          "path": ["api", "v1", "tareas", "lista", "1"],
          "query": [
            {
              "key": "estado",
              "value": "pendiente"
            },
            {
              "key": "prioridad",
              "value": "alta"
            }
          ]
        }
      }
    },
    {
      "name": "7. Update Tarea Estado",
      "request": {
        "method": "PATCH",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          },
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "\"completada\""
        },
        "url": {
          "raw": "{{base_url}}/api/v1/tareas/1/estado?nuevo_estado=completada",
          "host": ["{{base_url}}"],
          "path": ["api", "v1", "tareas", "1", "estado"],
          "query": [
            {
              "key": "nuevo_estado",
              "value": "completada"
            }
          ]
        }
      }
    },
    {
      "name": "8. Get Lista with Percentage",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": {
          "raw": "{{base_url}}/api/v1/listas/1",
          "host": ["{{base_url}}"],
          "path": ["api", "v1", "listas", "1"]
        }
      }
    }
  ]
}
```

#### **3. Workflow Paso a Paso**

1. **Health Check** → Verificar que API funciona
2. **Register** → Crear cuenta de usuario
3. **Login** → Obtener token JWT (se guarda automáticamente)
4. **Create Lista** → Crear lista de tareas
5. **Create Tarea** → Agregar tareas a la lista
6. **Get Tareas** → Ver tareas con filtros
7. **Update Estado** → Cambiar estado de tarea
8. **Get Lista** → Ver porcentaje de completitud

### 🧪 **Manual Testing Examples**

#### **Health Check**

```bash
curl http://localhost:8000/health
```

#### **Register User**

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "nombre_usuario": "testuser",
    "password": "password123"
  }'
```

#### **Login & Get Token**

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

---

## 🏛️ Arquitectura

### 📁 **Estructura del Proyecto**

```
todo-app/
├── app/
│   ├── api/
│   │   ├── deps/           # Dependencies (auth, database)
│   │   └── endpoints/      # Route handlers
│   ├── core/
│   │   ├── config.py       # Settings & configuration
│   │   ├── security.py     # JWT & password hashing
│   │   ├── email.py        # Email utilities
│   │   └── exceptions.py   # Custom exceptions
│   ├── db/
│   │   ├── models.py       # SQLAlchemy models
│   │   ├── session.py      # Database session
│   │   └── base.py         # Base model
│   ├── repositories/       # Data access layer
│   ├── services/           # Business logic layer
│   ├── schemas/            # Pydantic models (DTOs)
│   └── main.py             # FastAPI app
├── tests/
│   ├── api/                # API endpoint tests
│   └── services/           # Service layer tests
├── docker-compose.yml      # Docker services
├── Dockerfile              # Application container
├── requirements.txt        # Python dependencies
├── pytest.ini             # Test configuration
├── .flake8                 # Linting configuration
├── ruff.toml              # Modern linting
└── Makefile               # Development commands
```

### 🏗️ **Arquitectura por Capas**

#### **1. Presentation Layer (API)**

- **FastAPI routers** en `app/api/endpoints/`
- **Dependency injection** para auth y database
- **Request/Response validation** con Pydantic

#### **2. Application Layer (Services)**

- **Business logic** en `app/services/`
- **Use cases** y reglas de negocio
- **Orchestration** entre repositories

#### **3. Domain Layer (Models)**

- **SQLAlchemy models** en `app/db/models.py`
- **Pydantic schemas** en `app/schemas/`
- **Domain exceptions** en `app/core/exceptions.py`

#### **4. Infrastructure Layer**

- **Database repositories** en `app/repositories/`
- **External services** (email, etc.)
- **Configuration** en `app/core/config.py`

### 🛠️ **Tecnologías Utilizadas**

| Categoría            | Tecnología              | Propósito                         |
| -------------------- | ----------------------- | --------------------------------- |
| **Backend**          | FastAPI                 | API REST framework                |
| **Database**         | PostgreSQL + SQLAlchemy | Async ORM                         |
| **Auth**             | JWT + bcrypt            | Authentication & password hashing |
| **Testing**          | pytest + pytest-asyncio | Unit & integration tests          |
| **Validation**       | Pydantic                | Request/response validation       |
| **Containerization** | Docker + docker-compose | Development & deployment          |
| **Linting**          | flake8 + ruff + black   | Code quality                      |
| **Email**            | MailHog                 | Development email testing         |

---

## 📊 API Endpoints

### 🔐 **Authentication**

| Method | Endpoint                | Auth        | Description         |
| ------ | ----------------------- | ----------- | ------------------- |
| `POST` | `/api/v1/auth/register` | ❌ Public   | Registrar usuario   |
| `POST` | `/api/v1/auth/login`    | ❌ Public   | Login y obtener JWT |
| `GET`  | `/api/v1/auth/me`       | ✅ Required | Info usuario actual |
| `POST` | `/api/v1/auth/refresh`  | ✅ Required | Refrescar token     |
| `POST` | `/api/v1/auth/logout`   | ✅ Required | Logout              |

### 📋 **Listas de Tareas**

| Method   | Endpoint              | Auth        | Description              |
| -------- | --------------------- | ----------- | ------------------------ |
| `POST`   | `/api/v1/listas/`     | ✅ Required | Crear lista              |
| `GET`    | `/api/v1/listas/`     | ✅ Required | Obtener todas las listas |
| `GET`    | `/api/v1/listas/{id}` | ✅ Required | Obtener lista por ID     |
| `PUT`    | `/api/v1/listas/{id}` | ✅ Required | Actualizar lista         |
| `DELETE` | `/api/v1/listas/{id}` | ✅ Required | Eliminar lista           |

### ✅ **Tareas**

| Method   | Endpoint                                | Auth        | Description                    |
| -------- | --------------------------------------- | ----------- | ------------------------------ |
| `POST`   | `/api/v1/tareas/`                       | ✅ Required | Crear tarea                    |
| `GET`    | `/api/v1/tareas/{id}`                   | ✅ Required | Obtener tarea por ID           |
| `GET`    | `/api/v1/tareas/lista/{lista_id}`       | ✅ Required | Tareas por lista (con filtros) |
| `PUT`    | `/api/v1/tareas/{id}`                   | ✅ Required | Actualizar tarea               |
| `PATCH`  | `/api/v1/tareas/{id}/estado`            | ✅ Required | Cambiar estado                 |
| `PATCH`  | `/api/v1/tareas/{id}/asignar/{user_id}` | ✅ Required | Asignar usuario                |
| `DELETE` | `/api/v1/tareas/{id}`                   | ✅ Required | Eliminar tarea                 |

### 👥 **Usuarios (Bonus)**

| Method | Endpoint                 | Auth        | Description          |
| ------ | ------------------------ | ----------- | -------------------- |
| `GET`  | `/api/v1/users/me`       | ✅ Required | Mi perfil            |
| `GET`  | `/api/v1/users/me/tasks` | ✅ Required | Mis tareas asignadas |
| `GET`  | `/api/v1/users/me/stats` | ✅ Required | Mis estadísticas     |
| `GET`  | `/api/v1/users/`         | ✅ Required | Listar usuarios      |
| `GET`  | `/api/v1/users/search`   | ✅ Required | Buscar usuarios      |

### 🔍 **System**

| Method | Endpoint        | Auth      | Description    |
| ------ | --------------- | --------- | -------------- |
| `GET`  | `/health`       | ❌ Public | Health check   |
| `GET`  | `/`             | ❌ Public | API info       |
| `GET`  | `/docs`         | ❌ Public | Swagger UI     |
| `GET`  | `/openapi.json` | ❌ Public | OpenAPI schema |

### 📝 **Códigos de Respuesta**

| Código | Descripción                            |
| ------ | -------------------------------------- |
| `200`  | OK - Operación exitosa                 |
| `201`  | Created - Recurso creado               |
| `204`  | No Content - Eliminación exitosa       |
| `400`  | Bad Request - Datos inválidos          |
| `401`  | Unauthorized - Token inválido/faltante |
| `404`  | Not Found - Recurso no encontrado      |
| `409`  | Conflict - Recurso duplicado           |
| `422`  | Validation Error - Error de validación |

---

## 🔐 Autenticación

### 🔑 **JWT Setup**

#### **Token Structure**

```json
{
  "sub": "user_id",
  "email": "user@example.com",
  "exp": 1640995200,
  "iat": 1640908800
}
```

#### **Token Usage**

```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### 🚦 **Endpoints por Tipo**

#### **🌐 Públicos (No requieren token)**

- `GET /health`
- `GET /docs`
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`

#### **🔒 Protegidos (Requieren token)**

- **Todos los demás endpoints**
- Header requerido: `Authorization: Bearer {token}`

### 📱 **Flow de Autenticación**

1. **Register** → `POST /api/v1/auth/register`
2. **Login** → `POST /api/v1/auth/login` → Obtener `access_token`
3. **Use Token** → Header `Authorization: Bearer {token}` en requests
4. **Refresh** → `POST /api/v1/auth/refresh` (opcional)

### ⏰ **Token Expiration**

- **Duración**: 30 minutos (configurable)
- **Refresh**: Endpoint disponible para renovar
- **Auto-logout**: Cliente debe manejar expiración

---

## 📧 Servicios Adicionales

### 📮 **MailHog (Email Testing)**

#### **🌐 Web Interface**

```
http://localhost:8025
```

#### **📧 SMTP Server**

- **Host**: localhost
- **Port**: 1025
- **No Auth Required**

#### **✨ Funcionalidades**

- **Email capture** para todos los envíos
- **Web UI** para ver emails enviados
- **API REST** para automatización
- **No real delivery** (solo testing)

### 🗄️ **PostgreSQL Database**

#### **📊 Connection Info**

- **Host**: localhost
- **Port**: 5432
- **Database**: todo_db
- **User**: todo_user
- **Password**: todo_password

#### **📁 Persistent Data**

- **Volume**: `postgres_data`
- **Location**: `/var/lib/postgresql/data`

### 🛠️ **PgAdmin (Opcional)**

#### **🌐 Web Interface**

```
http://localhost:5050
```

#### **🔑 Credentials**

- **Email**: admin@todo-app.com
- **Password**: admin123

#### **💡 Uso**

```bash
# Iniciar PgAdmin (opcional)
docker-compose --profile tools up pgadmin
```

---

## 🐳 Docker Services

### 📋 **Services Overview**

```yaml
services:
  app: # FastAPI application
  db: # PostgreSQL database
  mailhog: # Email testing
  pgadmin: # Database admin (optional)
```

### 🌐 **Puertos y URLs**

| Servicio     | Puerto     | URL Interna          | URL Externa           |
| ------------ | ---------- | -------------------- | --------------------- |
| **App**      | 8000       | http://app:8000      | http://localhost:8000 |
| **Database** | 5432       | postgresql://db:5432 | localhost:5432        |
| **MailHog**  | 8025, 1025 | http://mailhog:8025  | http://localhost:8025 |
| **PgAdmin**  | 5050       | http://pgadmin:80    | http://localhost:5050 |

### 💾 **Volúmenes Persistentes**

```yaml
volumes:
  postgres_data: # Database data
  pgadmin_data: # PgAdmin settings
```

### 🔧 **Comandos Docker**

#### **🚀 Gestión de Servicios**

```bash
# Iniciar todos los servicios
docker-compose up -d

# Ver logs
docker-compose logs -f app

# Parar servicios
docker-compose down

# Reconstruir
docker-compose up --build
```

#### **🧪 Testing en Container**

```bash
# Ejecutar tests
docker-compose exec app pytest

# Shell en container
docker-compose exec app bash

# Ver archivos
docker-compose exec app ls -la
```

#### **🗄️ Database Operations**

```bash
# Conectar a PostgreSQL
docker-compose exec db psql -U todo_user -d todo_db

# Backup database
docker-compose exec db pg_dump -U todo_user todo_db > backup.sql

# Reset database
docker-compose down --volumes
docker-compose up -d
```

---

## 🛠️ Development

### 🎯 **Makefile Commands**

```bash
# Setup
make install          # Install dependencies
make install-dev      # Install + dev tools

# Development
make dev              # Run development server
make quality          # Lint + format code

# Testing
make test             # Run all tests
make test-cov         # Tests with coverage
make test-api         # API tests only
make coverage         # Generate HTML coverage

# Docker
make docker           # Build and run with Docker
make docker-down      # Stop Docker services
make docker-logs      # View app logs

# Linting & Formatting
make lint             # Run linting (ruff + flake8)
make format           # Format code (black)

# Cleanup
make clean            # Remove temp files
make clean-docker     # Clean Docker resources

# Utilities
make status           # Project status
make help             # Show all commands
```

### 📏 **Linting & Formatting**

#### **🔍 Linters Configurados**

- **flake8**: Classic Python linting
- **ruff**: Modern, fast linting + import sorting
- **black**: Code formatting

#### **⚡ Comandos**

```bash
# Auto-fix linting issues
make lint

# Format code
make format

# Check without changes
ruff check . --diff
black --check app/ tests/
```

#### **📁 Configuración**

- `.flake8`: flake8 configuration
- `ruff.toml`: ruff settings
- `pytest.ini`: pytest + coverage config

### 🔧 **Development Workflow**

1. **Setup**: `make install-dev`
2. **Develop**: `make dev`
3. **Test**: `make test-cov`
4. **Quality**: `make quality`
5. **Docker**: `make docker`

---

## 🔧 Configuration

### 🌍 **Environment Variables**

#### **📁 Files**

- `.env`: Development configuration
- `.env.example`: Template with defaults

#### **🗂️ Categories**

##### **Database**

```env
DATABASE_URL=postgresql+asyncpg://user:pass@host:port/db
DB_HOST=localhost
DB_PORT=5432
DB_USER=todo_user
DB_PASSWORD=todo_password
DB_NAME=todo_db
```

##### **JWT Authentication**

```env
JWT_SECRET_KEY=your-super-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
```

##### **Email (MailHog)**

```env
SMTP_HOST=localhost
SMTP_PORT=1025
SMTP_USERNAME=""
SMTP_PASSWORD=""
MAIL_FROM=noreply@todo-app.com
```

##### **Application**

```env
APP_NAME="Todo App"
APP_VERSION="1.0.0"
DEBUG=True
ENVIRONMENT=development
```

##### **CORS**

```env
ALLOWED_ORIGINS='["http://localhost:3000","http://localhost:8080"]'
```

### ⚙️ **Settings Files**

#### **🐍 app/core/config.py**

- Pydantic Settings model
- Environment variable loading
- Type validation
- Default values

#### **🏗️ Feature Flags**

```python
# Available features
FEATURES = [
    "CRUD Tareas",
    "JWT Auth",
    "Email Notifications"
]
```

### 🗄️ **Database Setup**

#### **🔄 Auto-Migration**

- **Development**: Tables created automatically on startup
- **Production**: Use Alembic for migrations

#### **📊 Database Models**

- `Usuario`: User accounts
- `ListaTarea`: Task lists with completion percentage
- `Tarea`: Individual tasks with states and priorities

#### **🔢 Enums**

- **Estados**: `pendiente`, `en_progreso`, `completada`
- **Prioridades**: `baja`, `media`, `alta`, `urgente`

---

## ❗ Troubleshooting

### 🐛 **Problemas Comunes**

#### **🚫 "Port 8000 already in use"**

```bash
# Ver qué usa el puerto
lsof -i :8000

# Matar proceso
kill -9 <PID>

# O usar otro puerto
uvicorn app.main:
```
