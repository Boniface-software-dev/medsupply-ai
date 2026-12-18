# MedSupply AI

### Healthcare Inventory Management & AI-Assisted Operations

[![Live Application](https://img.shields.io/badge/Live%20Application-Visit%20MedSupply%20AI-2563eb?style=for-the-badge)](https://medsupply-ai-umml.onrender.com/)
[![API Documentation](https://img.shields.io/badge/API%20Docs-Swagger-16a34a?style=for-the-badge)](https://medsupply-ai-jk8t.onrender.com/docs)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)

MedSupply AI is a full-stack healthcare inventory and supply-chain management application designed to improve stock visibility, inventory accountability, and operational decision-making.

The platform provides authenticated inventory workflows for managing medical products, warehouses, stock movements, and inventory levels. It combines a React-based operational dashboard with a Python FastAPI backend, relational database persistence, role-based authorization, and an AI-assisted inventory interface.

The project focuses on practical software engineering concerns: API design, data modelling, authentication, authorization, inventory consistency, tenant-aware data access, automated testing, and cloud deployment.

**Live application:** https://medsupply-ai-umml.onrender.com/

**API documentation:** https://medsupply-ai-jk8t.onrender.com/docs

---

## Table of Contents

- [MedSupply AI](#medsupply-ai)
    - [Healthcare Inventory Management \& AI-Assisted Operations](#healthcare-inventory-management--ai-assisted-operations)
  - [Table of Contents](#table-of-contents)
  - [Overview](#overview)
  - [Core Capabilities](#core-capabilities)
    - [1. Authentication and Authorization](#1-authentication-and-authorization)
    - [2. Product and Inventory Management](#2-product-and-inventory-management)
    - [3. Warehouse Management](#3-warehouse-management)
    - [4. Stock Movement Management](#4-stock-movement-management)
    - [5. Inventory Monitoring and Reconciliation](#5-inventory-monitoring-and-reconciliation)
    - [6. AI-Assisted Inventory Interaction](#6-ai-assisted-inventory-interaction)
  - [Architecture](#architecture)
    - [Frontend](#frontend)
    - [Backend](#backend)
    - [Persistence](#persistence)
    - [AI Integration](#ai-integration)
  - [Technology Stack](#technology-stack)
  - [Security and Access Control](#security-and-access-control)
  - [Inventory Data Isolation](#inventory-data-isolation)
  - [Project Structure](#project-structure)
  - [Getting Started](#getting-started)
    - [Prerequisites](#prerequisites)
    - [1. Clone the Repository](#1-clone-the-repository)
    - [2. Configure the Backend](#2-configure-the-backend)
    - [3. Configure Environment Variables](#3-configure-environment-variables)
    - [4. Initialize the Database](#4-initialize-the-database)
    - [5. Start the Backend](#5-start-the-backend)
    - [6. Start the Frontend](#6-start-the-frontend)
  - [Environment Configuration](#environment-configuration)
  - [Testing](#testing)
  - [API Reference](#api-reference)
  - [Deployment](#deployment)
    - [Production URLs](#production-urls)
  - [Engineering Considerations](#engineering-considerations)
  - [Limitations and Responsible Use](#limitations-and-responsible-use)
  - [Future Development](#future-development)
  - [License](#license)
  - [Author](#author)

---

## Overview

Healthcare inventory operations require accurate stock records, controlled access to operational data, and reliable tracking of inventory changes.

MedSupply AI addresses these requirements through a centralized application that supports:

- Product and warehouse management.
- Stock receipt and issue operations.
- Inventory balance tracking.
- Low-stock identification.
- Inventory reconciliation.
- Auditability of inventory movements.
- Role-based access to protected operations.
- AI-assisted interaction with inventory information.

The application is structured as an independently deployable frontend and backend, communicating through REST APIs.

## Core Capabilities

### 1. Authentication and Authorization

The backend implements authenticated access using JSON Web Tokens (JWT).

Key capabilities include:

- User authentication.
- Secure password hashing.
- Bearer-token authorization.
- Role-based access control (RBAC).
- Protected API routes.
- Permission checks at the backend level.

Supported application roles include:

- Administrator
- Warehouse Manager
- Procurement Officer
- Viewer
- Demo

Permissions are enforced by the backend rather than relying exclusively on frontend visibility.

### 2. Product and Inventory Management

The inventory module supports:

- Product registration and management.
- SKU identification and duplicate protection.
- Product categories and units of measurement.
- Unit-cost tracking.
- Reorder-level configuration.
- Expiry tracking for applicable products.
- Inventory balance monitoring.

### 3. Warehouse Management

The application supports warehouse records and associates inventory operations with specific storage locations.

Warehouse information includes:

- Warehouse codes.
- Warehouse names.
- Location information.
- Inventory associated with each warehouse.

### 4. Stock Movement Management

Inventory changes are recorded as explicit stock movements.

Supported movement types include:

- **Receipt:** Records incoming stock.
- **Issue:** Records outgoing stock.
- **Adjustment:** Records inventory corrections.

Movement records provide an operational history of stock changes and support inventory accountability.

### 5. Inventory Monitoring and Reconciliation

The application includes inventory monitoring capabilities for:

- Current stock balances.
- Low-stock identification.
- Reorder-level monitoring.
- Inventory movement history.
- Stock reconciliation checks.

These features provide a foundation for maintaining consistency between recorded inventory and operational stock activity.

### 6. AI-Assisted Inventory Interaction

MedSupply AI integrates Google's Gemini API to support an AI-assisted inventory interface.

The assistant provides a conversational interface for inventory-related questions and uses application inventory context to support its responses.

AI integration is handled by the backend. API credentials are maintained in server-side environment configuration rather than exposed through the browser.

Inventory context is scoped to the authenticated user's accessible data.

AI-generated information should be treated as operational assistance, not as an authoritative inventory record or an automated procurement decision.

---

## Architecture

The application follows a modular client-server architecture.

```mermaid
flowchart TD
    U[User] --> FE[React Frontend]
    FE -->|HTTPS / REST API| API[FastAPI Backend]

    API --> AUTH[Authentication & RBAC]
    API --> INV[Inventory Services]
    API --> AUDIT[Audit & Reconciliation]
    API --> AI[AI Assistant Service]

    AUTH --> DB[(SQLAlchemy ORM)]
    INV --> DB
    AUDIT --> DB

    DB --> SQLITE[SQLite - Local Development]
    DB --> PG[PostgreSQL - Production]

    AI --> GEMINI[Google Gemini API]
```

### Frontend

The React application provides the user interface for authentication, inventory operations, warehouse management, and operational monitoring.

### Backend

FastAPI exposes REST endpoints and coordinates application services, request validation, authentication, authorization, and database operations.

### Persistence

SQLAlchemy provides the ORM layer used to interact with relational databases.

SQLite supports local development, while PostgreSQL is used for the deployed application.

### AI Integration

The backend communicates with the Gemini API. AI-related requests are processed server-side, keeping provider credentials out of frontend code.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend framework | React |
| Frontend tooling | Vite |
| Frontend language | JavaScript |
| Styling | CSS |
| Backend language | Python |
| Backend framework | FastAPI |
| API server | Uvicorn |
| ORM | SQLAlchemy |
| Data validation | Pydantic |
| Local database | SQLite |
| Production database | PostgreSQL |
| Authentication | JWT |
| Password security | bcrypt-based hashing |
| Authorization | Role-Based Access Control |
| AI integration | Google Gemini API |
| Backend testing | Pytest |
| API documentation | OpenAPI / Swagger UI |
| Version control | Git and GitHub |
| Deployment | Render |

---

## Security and Access Control

Security is implemented across the application rather than being treated as a frontend-only concern.

The backend includes:

- Password hashing instead of storing plaintext passwords.
- JWT-based authentication.
- Role-based authorization.
- Protected API dependencies.
- Input validation through Pydantic schemas.
- Environment-based secret configuration.
- Restricted access to protected operational functions.
- User-scoped inventory access.

Sensitive configuration values, including database credentials, JWT secrets, and AI provider keys, should only be configured in the appropriate server environment.

Never commit `.env` files, production credentials, access tokens, or private account passwords to source control.

---

## Inventory Data Isolation

The application implements ownership-aware inventory access for the demo role.

Demo users can work with their own inventory records without being granted access to private administrator inventory.

Ownership filtering is applied to relevant inventory operations, including products, warehouses, stock balances, and movement-related data.

The AI assistant also receives authenticated user context so that inventory information is scoped to the requesting user's accessible records.

This approach demonstrates an important application-security principle: data access must be enforced by the backend, not merely hidden in the user interface.

---

## Project Structure

```text
medsupply-ai/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   │
│   ├── tests/
│   ├── create_demo.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── assets/
│       ├── App.jsx
│       ├── App.css
│       └── main.jsx
│
├── docs/
│   ├── architecture.md
│   ├── database-design.md
│   ├── roadmap-72h.md
│   └── security.md
│
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

The backend is organized by responsibility, separating API routes, core application logic, database configuration, models, schemas, and services.

---

## Getting Started

### Prerequisites

Install the following:

- Python 3.10 or later.
- Node.js and npm.
- Git.
- A code editor such as Visual Studio Code.

### 1. Clone the Repository

```bash
git clone https://github.com/Boniface-software-dev/medsupply-ai.git

cd medsupply-ai
```

### 2. Configure the Backend

```bash
cd backend

python -m venv .venv
```

Activate the virtual environment.

**Linux / macOS:**

```bash
source .venv/bin/activate
```

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Use the repository's `.env.example` as a reference for the required configuration.

Create a backend environment file and configure the appropriate local values before starting the application.

See [Environment Configuration](#environment-configuration).

### 4. Initialize the Database

From the `backend` directory:

```bash
python -m app.db.init_db
```

This initializes the database schema and runs the application's database initialization and migration routines.

### 5. Start the Backend

```bash
uvicorn app.main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

### 6. Start the Frontend

Open a second terminal:

```bash
cd medsupply-ai/frontend

npm install

npm run dev
```

The frontend development server will be available at:

```text
http://localhost:5173
```

Ensure the frontend API configuration points to the local backend.

---

## Environment Configuration

The project includes a `.env.example` file containing configuration placeholders.

Common configuration variables include:

| Variable | Purpose |
|---|---|
| `ENVIRONMENT` | Application environment |
| `JWT_SECRET` | JWT signing secret |
| `DATABASE_URL` | Database connection string |
| `CORS_ORIGINS` | Permitted frontend origins |
| `GEMINI_API_KEY` | Server-side Gemini API credential |
| `GEMINI_MODEL` | Gemini model configuration |

Example local configuration:

```env
ENVIRONMENT=development
JWT_SECRET=replace-with-a-secure-random-secret
DATABASE_URL=sqlite:///./medsupply.db
CORS_ORIGINS=["http://localhost:5173"]
GEMINI_API_KEY=replace-with-your-own-key
GEMINI_MODEL=your-supported-model
```

Generate a secure development JWT secret using:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

**Important:**

- Do not use example secrets in production.
- Do not commit `.env` files.
- Configure production secrets through the hosting provider's environment settings.
- Keep AI provider credentials on the backend.

---

## Testing

The backend uses Pytest and FastAPI's testing utilities.

Run the test suite from the backend directory:

```bash
pytest -v
```

The test suite covers important application behavior, including:

- Authentication.
- Authorization and role permissions.
- Inventory operations.
- Input validation.
- Security configuration.
- Audit-related behavior.
- Inventory reconciliation.
- Demo inventory isolation.

Run tests after modifying application services, schemas, authorization rules, or database behavior.

---

## API Reference

The backend exposes REST endpoints documented through OpenAPI.

**Live Swagger documentation:**

https://medsupply-ai-jk8t.onrender.com/docs

**Local Swagger documentation:**

http://127.0.0.1:8000/docs

**Health endpoint:**

```http
GET /api/health
```

The health endpoint provides application and database status information.

Use Swagger UI to inspect available endpoints, request schemas, authentication requirements, and response formats.

---

## Deployment

The application is deployed as separate frontend and backend services.

| Component | Deployment |
|---|---|
| Frontend | Render Static Site |
| Backend | Render Web Service |
| Production database | PostgreSQL |
| API server | Uvicorn |
| AI provider | Google Gemini API |

### Production URLs

**Application**

https://medsupply-ai-umml.onrender.com/

**Backend**

https://medsupply-ai-jk8t.onrender.com/

**API Documentation**

https://medsupply-ai-jk8t.onrender.com/docs

**Health Check**

https://medsupply-ai-jk8t.onrender.com/api/health

The frontend communicates with the backend through its configured API base URL.

Production configuration, including database connectivity, CORS settings, and application secrets, is managed through the deployment environment.

---

## Engineering Considerations

MedSupply AI explores several practical software engineering concepts:

**Separation of concerns**

The frontend, API layer, business logic, data models, schemas, and services have distinct responsibilities.

**Backend-enforced authorization**

Protected operations validate permissions on the server instead of depending solely on frontend controls.

**Relational data modelling**

SQLAlchemy provides a structured persistence layer with support for local and production relational databases.

**Inventory consistency**

Stock movements, validation, and reconciliation provide a foundation for maintaining reliable inventory records.

**Data ownership**

Ownership-aware filtering helps prevent users from accessing inventory records outside their authorized scope.

**Automated testing**

Backend tests provide a repeatable way to validate application behavior as the codebase evolves.

**Deployment and configuration**

The application separates frontend and backend deployment and uses environment-based configuration for production services.

---

## Limitations and Responsible Use

MedSupply AI is an active software engineering prototype and is not a certified healthcare information system.

It is intended to demonstrate inventory-management workflows and application architecture.

- Use synthetic or demonstration data.
- Do not enter real patient records or confidential healthcare information.
- AI-generated responses may be incomplete or inaccurate.
- Inventory records should be independently verified before operational decisions.
- The application has not been represented as compliant with healthcare regulatory or certification requirements.
- Additional security assessment, monitoring, rate limiting, backup procedures, and operational hardening are required before deployment in a regulated production healthcare environment.

---

## Future Development

Potential areas for continued engineering work include:

- Supplier and procurement management.
- Purchase order workflows.
- Advanced inventory analytics.
- Demand forecasting.
- Expiry-risk monitoring.
- Automated reporting.
- Improved AI-assisted inventory insights.
- Notification and alerting workflows.
- Expanded integration and API test coverage.
- CI/CD automation.
- Performance monitoring and observability.
- Enhanced production security controls.

---

## License

No open-source license has currently been specified.

Unless a license is added to the repository, users should not assume that the source code is licensed for unrestricted reuse, modification, or redistribution.

---

## Author

**Boniface Kimani Muguro**

Software Engineer | Full-Stack Development | AI Engineering

- GitHub: https://github.com/Boniface-software-dev/
- Portfolio: https://portfolio-frontend-swart-chi.vercel.app/

---

*MedSupply AI — Engineering reliable, secure, and intelligent healthcare inventory workflows.*