# MediaPlanner Backend (FastAPI)

## Setup & Run

```powershell
cd e:\MediaPlanner\media-planner-backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- API Base URL: `http://127.0.0.1:8000`
- Swagger Docs: `http://127.0.0.1:8000/docs`
- Database: SQLite (`media_planner.db` configured in `app/config.py`)

## Database Seeds

Run seeds manually (also runs automatically on app startup):

```powershell
python -m app.seeds
```

### Seeded Accounts (`app/seeds.py`)

| Account Type | Role | Name | Email | Password | Login Endpoint |
| --- | --- | --- | --- | --- | --- |
| Developer (`developer` table) | `developer` | `Developer Admin` | `dev@mediaplanner.com` | `dev12345` | `POST /developer/login` |
| Admin (`users` table) | `2` (Admin) | `admin` | `admin@gmail.com` | `admin` | `POST /auth/login` |
| Client (`users` table) | `1` (Client) | `user` | `user@gmail.com` | `user` | `POST /auth/login` |

## Roles

- `role = 1`: **Client** (default role on registration)
- `role = 2`: **Admin**
- `developer` table: **Developer Console** access (`/developer/*`)
