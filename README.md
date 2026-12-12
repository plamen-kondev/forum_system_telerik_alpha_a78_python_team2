# Hot Takes 🔥
A forum for unpopular opinions across categories like Food, Tech, Cars, Travel, Gaming and Music.
Users share opinions, argue in replies, vote on arguments and pick the most convincing one.
*Challenge opinions, not people.*

Repository URL: https://github.com/plamen-kondev/forum_system_telerik_alpha_a78_python_team2

## Features
- User registration, authentication and profiles.
- Topic creation, editing and deletion.
- Searching, filtering and sorting topics.
- Replies, likes and dislikes.
- Categories, tags and tag requests.
- Most Convincing Argument selection.
- Notifications and notification preferences.
- Reporting and administrator moderation.

## Tech stack
| Component | Technology |
|-----------|------------|
| Language | Python 3.14 |
| Backend | FastAPI |
| Database | MariaDB |
| Data Validation | Pydantic |
| Frontend | HTML, CSS, Jinja2, Bootstrap, JavaScript |
| Authentication | JWT, bcrypt |
| Application Server | Uvicorn |
| Testing | pytest, pytest-cov |
| Version Control | Git, GitHub |
| Project Management | Trello |

## Run locally

### Prerequisites

- Python 3.14
- Git
- MariaDB installed and running

For Windows users, see the [Windows Setup Guide](WINDOWS_SETUP.md).

### Linux / macOS

```bash
git clone https://github.com/plamen-kondev/forum_system_telerik_alpha_a78_python_team2.git
cd forum_system_telerik_alpha_a78_python_team2

python3.14 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env

mariadb < db/setup_user.sql
mariadb -h 127.0.0.1 -u forum_user -pforum_pass < db/schema.sql
mariadb -h 127.0.0.1 -u forum_user -pforum_pass < db/seed.sql

uvicorn app.main:app --reload
```

### Access the application

- Website: http://127.0.0.1:8000
- Swagger API documentation: http://127.0.0.1:8000/docs

### Important notes

- Use `sudo` or an administrative MariaDB account if required
  when running `setup_user.sql`.
- Make sure the database credentials in `.env` match your
  local database configuration.
- Replace the default `JWT_SECRET` with a secure value.
- Running `schema.sql` again will delete existing application data.

## Database

![Database relations](docs/er-diagram.png)

Source: [docs/er-diagram.md](docs/er-diagram.md)

## Architecture

```mermaid
flowchart TD
    A["Web Browser"] --> B["Web Routers"]
    F["REST API Client"] --> C["API Routers"]
    B --> D["Service Layer"]
    C --> D
    D --> E["Repository Layer"]
    E --> G[("MariaDB")]
    B --> H["Jinja2 Templates"]
```
### Layer Responsibilities

- **Router Layer** — Handles HTTP requests, input validation
  and responses.
- **Service Layer** — Implements business logic, application
  rules and permission checks.
- **Repository Layer** — Handles database access using
  parameterized SQL queries.
- **Database Layer** — Stores and manages relational data.
- **Presentation Layer** — Renders the user interface using
  Jinja2 templates, HTML, CSS and Bootstrap.

## Testing

The project uses pytest for unit testing, with a focus on
service-layer business logic, validation and access control.

Run all tests:

```bash
python -m pytest
```

Run tests with service-layer coverage:

```bash
python -m pytest --cov=app.services --cov-report=term-missing
```

## Demo Accounts

The database seed script provides demonstration accounts
for testing different user roles.

| Username | Password | Role |
|----------|----------|------|
| admin | hottakes123 | Administrator |
| nikol_d | hottakes123 | Regular user |
| georgi.p | hottakes123 | Regular user |
| troll_tony | hottakes123 | Blocked user |

These accounts are intended for local development and demonstration only.

## Project Management

Our team uses Trello to organize development tasks, assign responsibilities,
track progress, and manage deadlines.

We follow a Kanban-style workflow:

Backlog -> To Do -> In Progress -> Review -> Done

[Trello — Hot Takes Project Board](https://trello.com/b/syXP5LfH/hot-takes)

## Development Team

| Developer | Main Contributions |
|-----------|--------------------|
| **[Kristian Iliev](https://github.com/Kriskata1705)** | User management, authentication, administration |
| **[Plamen Kondev](https://github.com/plamen-kondev)** | Replies, voting, tags |
| **[Ivan-Vasil Genev](https://github.com/ivanvasilgenev)** | Topics, search, filtering, best reply selection |