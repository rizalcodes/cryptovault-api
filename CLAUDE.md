markdown# CLAUDE.md — CryptoVault API

## Project Context
- **Project Name:** CryptoVault API
- **Type:** REST API (Crypto/DeFi themed)
- **Description:** Personal Crypto Portfolio Tracker REST API
- **Developer:** Rizal (@rizalcodes)
- **GitHub:** github.com/rizalcodes/cryptovault-api
- **Goal:** Showcase backend skills for CV & Upwork portfolio

---

## Tech Stack
- **Language:** Python 3.14
- **Framework:** FastAPI
- **Database:** PostgreSQL 16
- **ORM:** SQLAlchemy
- **Authentication:** JWT (JSON Web Tokens)
- **Password Hashing:** bcrypt
- **Data Validation:** Pydantic
- **Server:** Uvicorn
- **Environment:** Python-dotenv
- **OS:** Windows 10
- **Editor:** VS Code + Claude Code Extension
- **Deployment:** Contabo VPS via MobaXterm

---

## Project Structure
cryptovault-api/

├── CLAUDE.md

├── .env

├── .gitignore

├── requirements.txt

├── main.py

├── app/

│   ├── init.py

│   ├── database.py

│   ├── models/

│   │   ├── init.py

│   │   ├── user.py

│   │   ├── portfolio.py

│   │   ├── holding.py

│   │   └── transaction.py

│   ├── routers/

│   │   ├── init.py

│   │   ├── auth.py

│   │   ├── portfolios.py

│   │   ├── holdings.py

│   │   ├── transactions.py

│   │   ├── prices.py

│   │   └── analytics.py

│   ├── schemas/

│   │   ├── init.py

│   │   ├── user.py

│   │   ├── portfolio.py

│   │   ├── holding.py

│   │   └── transaction.py

│   └── utils/

│       ├── init.py

│       ├── auth.py

│       └── coingecko.py

└── alembic/

└── versions/

---

## Coding Style Rules
- Always use **type hints** on all functions
- Use **snake_case** for variables and functions
- Use **PascalCase** for class names
- Maximum **50 lines per function** — split if longer
- Always add **docstrings** on every function
- Use **f-strings** for string formatting
- Keep imports organized: stdlib → third-party → local
- Never use magic numbers — use constants instead
- Always write **full uncut code** — no partial edits

---

## Security Rules
- **NEVER** hardcode secrets, API keys, or passwords in code
- **ALWAYS** load secrets from `.env` via python-dotenv
- **ALWAYS** hash passwords using **bcrypt** — never store plain text
- Use **SQLAlchemy ORM** only — never raw SQL (prevents SQL injection)
- **JWT tokens** must have expiry time (access: 30min, refresh: 7days)
- **ALWAYS** validate all user input using **Pydantic schemas**
- Never expose internal error details to API response
- Always use **HTTPS** in production
- Add `.env` to `.gitignore` — never push secrets to GitHub
- Sanitize all inputs before database operations

---

## Error Handling Rules
- Always wrap database operations in **try/except**
- Return proper **HTTP status codes:**
  - 200: Success
  - 201: Created
  - 400: Bad Request
  - 401: Unauthorized
  - 403: Forbidden
  - 404: Not Found
  - 500: Internal Server Error
- Never return raw exception messages to client
- Always log errors properly
- Use **HTTPException** from FastAPI for API errors

---

## API Response Format
Always return consistent JSON response:
```json
{
  "status": "success",
  "message": "Description here",
  "data": {}
}
```

For errors:
```json
{
  "status": "error", 
  "message": "Error description",
  "data": null
}
```

---

## Git & GitHub Rules
- Commit message format: `type: short description`
- Types: `feat`, `fix`, `docs`, `refactor`, `test`
- Examples:
  - `feat: add JWT authentication endpoint`
  - `fix: resolve password hashing issue`
  - `docs: update README with API endpoints`
- Always push to GitHub after each phase complete
- Never push `.env` file to GitHub
- Never push `__pycache__` folders

---

## Development Rules
- Build and test one endpoint at a time
- Test every endpoint in **Postman** before moving to next
- Always run `uvicorn main:app --reload` for development
- Database changes must go through **Alembic migrations**
- Every new feature needs proper **Pydantic schema**
- Follow the phase roadmap — don't skip phases

---

## Roadmap
- Phase 1 → Environment Setup + Project Structure
- Phase 2 → Database Models + Migrations  
- Phase 3 → Auth System (JWT)
- Phase 4 → Portfolio & Holdings CRUD
- Phase 5 → Transaction History
- Phase 6 → Price Integration (CoinGecko)
- Phase 7 → Analytics Endpoints
- Phase 8 → Landing Page (Claude Design)
- Phase 9 → README + Deploy ke VPS