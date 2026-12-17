# MedSupply AI

**Healthcare Inventory and Supply Chain Management Platform**

MedSupply AI is a full-stack healthcare operations prototype designed to improve inventory visibility, stock accountability, and supply-chain workflows.

The project establishes a secure foundation for managing medical inventory, recording stock movements, enforcing role-based permissions, and maintaining an auditable history of inventory activity. It is designed with future AI-assisted procurement and operational intelligence capabilities in mind.

> **Project status:** Active development prototype. Core backend workflows and an initial React dashboard are implemented. AI-assisted features are planned.

## Project Objectives

- Improve visibility into healthcare inventory.
- Track stock receipts and issues.
- Enforce role-based access to operational functions.
- Maintain an audit trail of inventory movements.
- Establish a foundation for procurement and supplier workflows.
- Introduce AI-assisted operational insights in future development.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI |
| Database | SQLAlchemy, SQLite for local development, PostgreSQL configuration |
| Authentication | JWT, bcrypt |
| Authorization | Role-Based Access Control (RBAC) |
| Testing | Pytest, FastAPI TestClient |
| Deployment foundation | Docker, Docker Compose |

## Implemented Features

### 1. Authentication and Access Control
- User authentication with JWT bearer tokens.
- Password hashing with bcrypt.
- Role-based permissions.
- Protected API endpoints.
- Production safeguards for JWT secrets.

Supported roles:
- Administrator
- Warehouse Manager
- Procurement Officer
- Viewer

### 2. Inventory Management
- Product inventory records.
- Stock receipt operations.
- Stock issue operations.
- Quantity validation.
- Duplicate SKU protection.
- Expiry-date validation for expiry-tracked products.
- Stock reconciliation.
- Low-stock identification.

### 3. Audit and Accountability
- Inventory movement records.
- Audit logging for stock operations.
- Permission-controlled audit access.
- Inventory reconciliation checks.

### 4. React Dashboard
- Initial operational dashboard.
- Backend health monitoring.
- API documentation access.
- Overview of implemented capabilities.
- Development roadmap.

## Architecture

```text
                  MedSupply AI
                       |
          +------------+------------+
          |                         |
     React Frontend             FastAPI Backend
       (Vite)                       |
          |              +----------+----------+
          |              |          |          |
          +----------> Authentication Inventory Audit
                         |          |          |
                         +----------+----------+
                                    |
                              SQLAlchemy ORM
                                    |
                         SQLite / PostgreSQL
```

## Project Structure

```text
medsupply-ai/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── public/
│   └── src/
│       ├── assets/
│       ├── App.jsx
│       ├── App.css
│       └── main.jsx
├── docs/
│   ├── architecture.md
│   ├── database-design.md
│   ├── roadmap-72h.md
│   └── security.md
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Boniface-software-dev/medsupply-ai.git
cd medsupply-ai
```

### 2. Start the backend

```bash
cd backend

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

python -m app.db.init_db

uvicorn app.main:app --reload
```

Backend API:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

Health endpoint:

`http://127.0.0.1:8000/api/health`

### 3. Start the frontend

Open a second terminal:

```bash
cd medsupply-ai/frontend

npm install
npm run dev
```

Frontend:

`http://localhost:5173`

## Running Tests

From the backend directory:

```bash
pytest -v
```

The initial backend test suite contains 24 passing tests covering authentication, authorization, inventory operations, configuration safeguards, audit logging, and reconciliation.

## Security Considerations

Security is incorporated into the initial backend foundation:

- Password hashing using bcrypt.
- JWT-based authentication.
- Role-based authorization.
- Production JWT secret validation.
- Input validation through Pydantic schemas.
- Restricted audit access.
- Environment-based configuration.
- Exclusion of environment secrets and local database files from Git.

This is a development prototype, not a production-certified healthcare system. Production deployment would require additional security reviews, operational controls, compliance assessment, and infrastructure hardening.

## Development Roadmap

The following capabilities are planned, not yet implemented:

- Supplier management.
- Purchase order management.
- Procurement workflow automation.
- AI-assisted document analysis.
- Demand forecasting and inventory insights.
- Intelligent low-stock recommendations.
- Business Central integration.
- Operational reporting and analytics.

## Engineering Focus

MedSupply AI explores the engineering foundations of secure healthcare operations software, including API design, database modelling, authentication, authorization, inventory consistency, auditability, automated testing, and future AI integration.

## Author

**Boniface Kimani Muguro**

Software Engineer | Full-Stack Development | AI Engineering

GitHub: https://github.com/Boniface-software-dev/

Portfolio: https://portfolio-frontend-swart-chi.vercel.app/

---

*MedSupply AI — Building a stronger foundation for healthcare supply operations.*