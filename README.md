# NEXUS - Semantic Layer & Ontology Manager

A lightweight, open-source semantic layer that sits over your data warehouse, providing ontology management, query compilation, and API endpoints for data access.

## Features

- **Ontology Management**: Define concepts, properties, and relationships
- **Semantic Layer**: Map concepts to SQL queries
- **Query Compiler**: Generate optimized SQL from ontology and endpoint definitions
- **API Engine**: Create REST endpoints with filtering, ordering, and joins
- **Analytics Support**: Support for both entity access and derived analytics concepts

## Tech Stack

- FastAPI
- SQLAlchemy + Alembic
- PostgreSQL (for metadata storage)
- Support for PostgreSQL, Snowflake, BigQuery warehouses

## Setup

### 1. Install Dependencies

```bash
poetry install
```

### 2. Configure Database

Create a `.env` file:

```bash
cp .env.example .env
```

Edit `.env` with your database connection:
```
DATABASE_URL=postgresql://user:password@localhost/nexus
```

### 3. Run Migrations

```bash
poetry run alembic upgrade head
```

### 4. Seed Example Data (Optional)

```bash
poetry run python scripts/seed_example.py
```

### 5. Run the Application

```bash
poetry run uvicorn app.main:app
```

The API will be available at http://localhost:8000

## API Documentation

Interactive API docs are available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Core Concepts

### Ontology Structure

- **Concepts**: Entities in your domain (Customer, Order, etc.)
- **Properties**: Attributes of concepts (email, name, price, etc.)
- **Relationships**: How concepts relate to each other
- **ConceptQueries**: SQL queries that materialize concepts

### Endpoint Configuration

- **Endpoints**: REST API endpoints based on concepts
- **Properties**: Which properties to include in responses
- **Filters**: Query parameters for filtering
- **Orders**: Sorting configuration
- **Joins**: Include related concept data

## Example Usage

### Create a Concept

```bash
curl -X POST http://localhost:8000/api/ontology/concepts \
  -H "Content-Type: application/json" \
  -d '{
    "namespace": "commerce",
    "name": "customer",
    "display_name": "Customer",
    "description": "Customer entity"
  }'
```

### Define Properties

```bash
curl -X POST http://localhost:8000/api/ontology/properties \
  -H "Content-Type: application/json" \
  -d '{
    "concept_id": "<concept-uuid>",
    "name": "email",
    "display_name": "Email",
    "data_type": "string",
    "is_identifier": true
  }'
```

### Create an Endpoint

```bash
curl -X POST http://localhost:8000/api/endpoints \
  -H "Content-Type: application/json" \
  -d '{
    "name": "customers",
    "route": "/api/customers",
    "subject_concept_id": "<concept-uuid>",
    "response_format": "json",
    "limit_default": 100
  }'
```

### Execute an Endpoint

```bash
curl http://localhost:8000/execute/<endpoint-uuid>?email=user@example.com&limit=10
```

## Architecture

```
NEXUS
├── Database (PostgreSQL)
│   └── Stores ontology metadata and endpoint definitions
├── Query Compiler
│   └── Generates SQL from ontology + endpoint config
├── Execution Layer
│   └── Runs queries against data warehouse
└── API Layer
    └── REST endpoints for data access
```

## Development

### Project Structure

```
nexus/
├── alembic/              # Database migrations
├── nexus/
│   ├── api/             # API endpoints
│   ├── core/            # Core business logic
│   ├── db/              # Database configuration
│   ├── models/          # SQLAlchemy models
│   └── main.py          # FastAPI application
├── scripts/             # Utility scripts
├── tests/               # Test suite
└── run.py              # Application runner
```

### Running Tests

```bash
poetry run pytest
```

## License

GNU GPL-3
