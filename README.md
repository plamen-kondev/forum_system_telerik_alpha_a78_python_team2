# Hot Takes

A forum for unpopular opinions. Post a take, defend it in the replies, and let the community vote on which arguments are actually convincing.

*Challenge opinions, not people.*

Team project for the Telerik Academy Python Alpha program, built by three developers with FastAPI, MariaDB and server-rendered Jinja2 pages, plus a full REST API for the same features.

![Home page](docs/screenshots/home.png)

## Contents

- [Features](#features)
- [Screenshots](#screenshots)
- [Tech stack](#tech-stack)
- [Run locally](#run-locally)
- [Demo accounts](#demo-accounts)
- [Architecture](#architecture)
- [Database](#database)
- [REST API](#rest-api)
- [Design decisions](#design-decisions)
- [Testing](#testing)
- [Project management](#project-management)
- [Team](#team)

## Features

What each kind of visitor can do:

| | Guest | User | Admin |
|---|:---:|:---:|:---:|
| Browse, search, filter and sort public topics | ✓ | ✓ | ✓ |
| Read replies and see vote counts | ✓ | ✓ | ✓ |
| Register, log in, edit own profile | | ✓ | ✓ |
| Create, edit and delete own topics, add tags | | ✓ | ✓ |
| Reply to topics, like or dislike replies | | ✓ | ✓ |
| Pick the **Most Convincing Argument** in own topics | | ✓ | ✓ |
| Read and reply in private topics they are a member of | | ✓ | ✓ |
| Get notifications and choose which ones | | ✓ | ✓ |
| Report a topic, a reply or a user | | ✓ | ✓ |
| Request a new tag | | ✓ | ✓ |
| Lock and unlock topics, delete any topic or reply | | | ✓ |
| Block users, promote and demote admins | | | ✓ |
| Review reports and act on them | | | ✓ |
| Create tags and approve tag requests | | | ✓ |

A **blocked** user can still log in and read, but can't post, reply, vote or report.

**Highlights**

- **Most Convincing Argument.** The author of a topic marks the reply that convinced them. The reply gets a badge and its author is notified.
- **Notifications.** A bell in the navigation bar shows the unread count and refreshes on its own every 15 seconds. Users get notified about replies in their own topics and in topics they joined, and can switch each kind off in their profile.
- **Reports and moderation.** Users report content or its author with a reason. Admins get notified, review everything in one place and resolve it with one click: dismiss, delete, lock the topic or block the author.
- **Profile.** Account settings, the user's own topics, the topics they took part in, and notification settings, all in tabs.
- **Light and dark mode**, remembered per browser.

## Screenshots

| Topic with replies, votes and the Most Convincing Argument | Notifications |
|---|---|
| ![Topic page](docs/screenshots/topic.png) | ![Notifications](docs/screenshots/notifications.png) |

| Admin: reports | Dark mode |
|---|---|
| ![Admin reports](docs/screenshots/admin-reports.png) | ![Dark mode](docs/screenshots/topics-dark.png) |

## Tech stack

| Area | Technology |
|---|---|
| Language | Python 3.13+ |
| Web framework | FastAPI, Uvicorn |
| Database | MariaDB, raw parameterized SQL (no ORM) |
| Validation | Pydantic |
| Frontend | Jinja2 templates, Bootstrap 5, Bootstrap Icons, vanilla JavaScript |
| Authentication | JWT (HS256), bcrypt password hashing |
| Testing | pytest, pytest-cov, unittest.mock |
| Workflow | Git and GitHub (feature branches, pull requests, code review), Trello |

## Run locally

### Prerequisites

- Python 3.13 or newer
- MariaDB, installed and running
- Git

Windows users: see the [Windows setup guide](WINDOWS_SETUP.md).

### macOS / Linux

```bash
# 1. Get the code
git clone https://github.com/plamen-kondev/forum_system_telerik_alpha_a78_python_team2.git
cd forum_system_telerik_alpha_a78_python_team2

# 2. Virtual environment and dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Settings (then put your own value in JWT_SECRET)
cp .env.example .env

# 4. Database: user, tables, demo data
sudo mariadb < db/setup_user.sql
mariadb -h 127.0.0.1 -u forum_user -pforum_pass < db/schema.sql
mariadb -h 127.0.0.1 -u forum_user -pforum_pass < db/seed.sql

# 5. Start the server
uvicorn app.main:app --reload
```

Then open:

- Website: http://127.0.0.1:8000
- Interactive API docs (Swagger): http://127.0.0.1:8000/docs

**Good to know**

- `setup_user.sql` creates the `hot_takes` database and the `forum_user` account, so it needs an admin MariaDB account (`sudo` on most systems).
- The values in `.env` must match your database. The defaults match `setup_user.sql`.
- Running `schema.sql` again **deletes all data**. Run `seed.sql` after it to get the demo data back.

## Demo accounts

All demo accounts use the password **`hottakes123`**.

| Username | Role | Good for trying |
|---|---|---|
| `admin` | Admin | Admin panel, reports (4 open ones are waiting), locking topics |
| `nikol_d` | User | Notifications (has unread ones), Most Convincing Argument in her topics |
| `georgi.p` | User | Replying, voting, reporting |
| `troll_tony` | Blocked user | What a blocked account can and can't do |

These accounts are for local development and demos only.

## Architecture

The code is split into layers, and each layer only talks to the one below it.

```mermaid
flowchart TD
    Browser["Web browser"] --> Web["Web routers<br/>app/routers/web"]
    Client["REST API client"] --> Api["API routers<br/>app/routers/api"]
    Web --> Templates["Jinja2 templates"]
    Web --> Services["Services<br/>app/services"]
    Api --> Services
    Services --> Repos["Repositories<br/>app/repositories"]
    Repos --> DB[("MariaDB")]
```

| Layer | Responsibility |
|---|---|
| **Routers** | HTTP only: read the request, check who is logged in, call a service, return JSON or a page. The web and API routers share the same services. |
| **Services** | All business rules and permission checks (who may edit what, what a blocked user can do, private topic access). They raise typed errors that are turned into the right HTTP status codes in one place. |
| **Repositories** | SQL queries with `?` parameters, nothing else. |
| **Models** | Pydantic models for request validation and responses. |

```
app/
├── common/          # auth dependencies, JWT, error types and handlers
├── models/          # Pydantic models
├── repositories/    # SQL
├── services/        # business rules
├── routers/
│   ├── api/         # JSON endpoints (/api/...)
│   └── web/         # HTML pages
├── templates/       # Jinja2
└── static/          # CSS and JavaScript
db/                  # setup_user.sql, schema.sql, seed.sql
tests/services/      # unit tests for every service
docs/                # ER diagram, screenshots
```

## Database

12 tables. `schema.sql` creates them, `seed.sql` fills them with demo data: 10 users, 15 topics in 6 categories, 36 replies, votes, tags, notifications and reports.

![Database relations](docs/er-diagram.png)

The diagram source is in [docs/er-diagram.md](docs/er-diagram.md) (Mermaid).

## REST API

Every feature of the website is also available as JSON under `/api`. The full interactive documentation is at `/docs`. To call protected endpoints, log in with `POST /api/auth/login` and send the token as `Authorization: Bearer <token>`.

Access: **Public** = no login, **User** = logged in (and not blocked, for actions that create content), **Admin** = admins only.

| Method | Endpoint | Description | Access |
|---|---|---|---|
| **Auth** | | | |
| POST | `/api/auth/register` | Register | Public |
| POST | `/api/auth/login` | Log in, returns a JWT | Public |
| GET | `/api/auth/me` | Current user | User |
| **Topics** | | | |
| GET | `/api/topics` | List public topics with search, category, tag and sorting | Public |
| GET | `/api/topics/{id}` | One topic (private topics only for members) | Public |
| POST | `/api/topics` | Create a topic | User |
| PATCH | `/api/topics/{id}` | Edit own topic | User |
| DELETE | `/api/topics/{id}` | Delete own topic (admins: any) | User |
| PATCH | `/api/topics/{id}/best-reply` | Pick the Most Convincing Argument | User (author) |
| PATCH | `/api/topics/{id}/lock` | Lock or unlock | Admin |
| **Replies and votes** | | | |
| GET | `/api/topics/{id}/replies` | Replies of a topic | Public |
| POST | `/api/topics/{id}/replies` | Reply | User |
| PUT | `/api/replies/{id}` | Edit own reply | User |
| DELETE | `/api/replies/{id}` | Delete own reply (admins: any) | User |
| PUT | `/api/replies/{id}/vote` | Like or dislike | User |
| DELETE | `/api/replies/{id}/vote` | Remove vote | User |
| GET | `/api/replies/{id}/votes` | Vote counts | Public |
| **Users** | | | |
| GET | `/api/users/{id}` | Public profile | Public |
| PUT | `/api/users/me` | Edit own profile | User |
| GET | `/api/users` | Search users | Admin |
| PUT | `/api/users/{id}/block` | Block or unblock | Admin |
| PUT | `/api/users/{id}/role` | Promote or demote | Admin |
| **Tags** | | | |
| GET | `/api/tags` | All tags | Public |
| POST | `/api/tags/requests` | Request a new tag | User |
| POST | `/api/tags` | Create a tag | Admin |
| DELETE | `/api/tags/{id}` | Delete a tag | Admin |
| GET | `/api/tags/requests` | Pending tag requests | Admin |
| POST | `/api/tags/requests/{id}/approve` | Approve a request | Admin |
| POST | `/api/tags/requests/{id}/reject` | Reject a request | Admin |
| **Notifications** | | | |
| GET | `/api/notifications` | Latest notifications | User |
| GET | `/api/notifications/unread-count` | Unread count (used by the bell) | User |
| POST | `/api/notifications/{id}/read` | Mark one as read | User |
| POST | `/api/notifications/read-all` | Mark all as read | User |
| **Reports** | | | |
| POST | `/api/reports` | Report a topic, a reply or a user | User |
| GET | `/api/reports?status=open` | List reports | Admin |
| POST | `/api/reports/{id}/resolve` | Resolve: dismiss, delete, lock or block | Admin |

## Design decisions

A few choices we made on purpose, and why.

**One token, two ways to send it.** Login returns a JWT. API clients send it in the `Authorization` header. The website stores the same token in an `HttpOnly`, `SameSite=Lax` cookie, so JavaScript can't read it (protection against XSS) and other sites can't make the browser send it with their requests (basic CSRF protection). One dependency reads both, so the API and the website share the same authentication code.

**Rules live in the services, not in the routers.** Permission checks such as "only the author can edit" or "only members can see a private topic" are in the service layer. That way the website and the API can't drift apart, and the rules are covered by unit tests without a running server or database.

**Raw SQL with parameters instead of an ORM.** Every query is written by hand with `?` placeholders. The SQL stays visible and easy to reason about, and values are never pasted into a query string, which rules out SQL injection.

**One table for all reports.** Topics, replies and users are reported through a single `reports` table with a `target_type` column, instead of three nearly identical tables. Each report keeps a **snapshot** of the reported text, so an admin still sees what was reported even after the content is deleted. One admin decision closes every open report about the same thing.

**Notifications without WebSockets.** The bell asks the server for the unread count every 15 seconds and pauses while the tab is in the background. For a forum this is near real time, and it needs no extra infrastructure. The database calculates how old each notification is, so the "5 min ago" text is correct in every time zone, and notification text is inserted with `textContent`, never as HTML.

**A failing side effect never breaks the main action.** If sending a notification fails, the reply or report is still saved and the error is logged.

**Post/Redirect/Get for every form.** After a form is submitted, the server redirects back to a normal page. Refreshing the page never sends the form twice.

## Testing

The service layer, where all business rules live, is covered by unit tests. Repositories and other services are replaced with `unittest.mock`, so the tests need no database and run in a few seconds.

- **162 tests**
- **99% coverage** of `app/services`

```bash
# run all tests
python -m pytest

# with a coverage report for the services
python -m pytest --cov=app/services --cov-report=term-missing
```

## Project management

We planned and tracked the work on a Kanban board in Trello: **Backlog → To Do → In Progress → Review → Done**.

Every feature was built on its own branch and merged through a pull request after a review by another team member. Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/).

[Hot Takes board on Trello](https://trello.com/b/syXP5LfH/hot-takes)

## Team

| | Main contributions |
|---|---|
| **[Kristiyan Iliev](https://github.com/Kriskata1705)** | Registration, login and JWT authentication (header and cookie), user profile with tabs, admin panel for users (search, block, promote), home page with community stats, dark mode, database schema, seed data and ER diagram, notifications (bell with live count, notification settings), reports and moderation (report modal, admin review), README |
| **[Ivan-Vasil Genev](https://github.com/ivanvasilgenev)** | Topics (create, edit, delete), topic list with search, filters and sorting, topic pages and forms, private topic access, locking topics, Most Convincing Argument with notifications, Windows setup guide |
| **[Plamen Kondev](https://github.com/plamen-kondev)** | Replies (create, edit, delete), likes and dislikes with live updates, reply access in private topics, tags, topic tags and tag requests, repository setup |