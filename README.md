# AMS Facilities Manager

A facilities management web app I built for AMS. It tracks buildings, floors, rooms, and which staff member is assigned to which room, with an executive dashboard for occupancy reporting.

Built with FastAPI, SQLAlchemy, and SQLite, using server-rendered Jinja2 templates. No JS framework, no build step, just Python and HTML.

## What it does

- **Login** session-based authentication, every page is protected
- **Executive Dashboard** live occupancy rate, vacancy count, and a per-building utilization breakdown
- **Rooms** full list sorted by building, floor, and room number. Assign or unassign staff to any room in real time. Add or delete rooms
- **People** add, edit, and remove staff. See at a glance who is assigned where

If you assign someone to a room, it automatically clears any room they were previously in, so no one ends up "in" two rooms at once.

## Tech stack

| Layer | Tool |
|---|---|
| Backend | FastAPI |
| ORM | SQLAlchemy |
| Database | SQLite (swappable, see below) |
| Templates | Jinja2 |
| Sessions | Starlette `SessionMiddleware` |
| Config | `python-dotenv` |

## Data model

```
Building → Floor → Room ← Person
```

A Room belongs to one Floor, a Floor belongs to one Building, and a Room optionally points to one Person. NULL means the room is empty.

## Getting started

```bash
git clone https://github.com/DevNom7/ams-facilities-manager.git
cd ams-facilities-manager

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///./ams.db
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your-password-here
```

Seed the database with some sample buildings, floors, people, and rooms:

```bash
python seed.py
```

Run it:

```bash
uvicorn main:app --reload
```

Go to `http://localhost:8000` and log in with whatever you put in your `.env` file.

## Switching databases

This is built on SQLAlchemy, so moving off SQLite is just a config change, not a code change.

1. Install the driver for your database. `pip install pymysql` for MySQL, or `pip install pyodbc` for MS SQL Server
2. Update `DATABASE_URL` in `.env`:
   ```
   # MySQL
   DATABASE_URL=mysql+pymysql://user:password@host/ams

   # MS SQL Server
   DATABASE_URL=mssql+pyodbc://user:password@server/ams?driver=ODBC+Driver+17+for+SQL+Server
   ```
3. Remove the SQLite only `connect_args={"check_same_thread": False}` line in `database.py`

Everything else, the models, the queries, the routes, stays exactly the same.

## Project structure

```
main.py             routes
models.py           SQLAlchemy models (Building, Floor, Room, Person)
database.py         engine, session, .env config
seed.py             sample data loader
templates/          Jinja2 HTML templates
  base.html
  login.html
  dashboard.html
  rooms.html
  add_room.html
  people.html
  edit_person.html
requirements.txt
.env                not committed, see Getting started
```

## Security notes

This is a demo build. Before this goes anywhere near production:

- Swap the hardcoded single user login for a real users table with hashed passwords (bcrypt)
- Add role based access so a facilities manager sees something different than an executive
- Generate a real random SECRET_KEY for the session middleware, not the placeholder one

## What I'd add next

- Search and filtering on the rooms list
- CSV and PDF export for facilities reports
- An audit log, who assigned who and when
- Role based access control

---

Engineered by [Naim Lindsay](https://naimlindsay.com)
