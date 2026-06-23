from fastapi import FastAPI, Request, Depends, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware
from dotenv import load_dotenv
import os
import models
from database import engine, get_db

load_dotenv()

# Creates all the database tables on startup if they don't exist yet
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="AMS Facilities Manager")

# Signs the session cookie so login state can't be tampered with
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY"))

templates = Jinja2Templates(directory="templates")

# Credentials loaded from .env - not hardcoded
USERNAME = os.getenv("ADMIN_USERNAME")
PASSWORD = os.getenv("ADMIN_PASSWORD")

# Landing page - sends you to dashboard if logged in, login page if not
@app.get("/", response_class=HTMLResponse)
def root(request: Request):
    if not request.session.get("user"):
        return RedirectResponse(url="/login")
    return RedirectResponse(url="/dashboard")

@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": None})

# Checks credentials, sets the session, sends you to the dashboard
@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    if username == USERNAME and password == PASSWORD:
        request.session["user"] = username
        return RedirectResponse(url="/dashboard", status_code=302)
    return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials"})

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login")

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    if not request.session.get("user"):
        return RedirectResponse(url="/login")
    buildings = db.query(models.Building).all()
    rooms = db.query(models.Room).all()
    people = db.query(models.Person).all()
    empty_rooms = db.query(models.Room).filter(models.Room.person_id == None).count()
    total_rooms = len(rooms)
    assigned_rooms = total_rooms - empty_rooms
    occupancy_rate = round((assigned_rooms / total_rooms) * 100) if total_rooms else 0
    unassigned_people = sum(1 for person in people if not person.rooms)

    # Build a summary row per building for the dashboard table
    building_summaries = []
    for building in buildings:
        building_rooms = [room for floor in building.floors for room in floor.rooms]
        building_total = len(building_rooms)
        building_assigned = sum(1 for room in building_rooms if room.person_id is not None)
        building_rate = round((building_assigned / building_total) * 100) if building_total else 0
        building_summaries.append({
            "name": building.name,
            "address": building.address,
            "floors": len(building.floors),
            "total_rooms": building_total,
            "assigned_rooms": building_assigned,
            "empty_rooms": building_total - building_assigned,
            "occupancy_rate": building_rate
        })

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "buildings": buildings,
        "building_summaries": building_summaries,
        "total_rooms": total_rooms,
        "total_people": len(people),
        "empty_rooms": empty_rooms,
        "assigned_rooms": assigned_rooms,
        "occupancy_rate": occupancy_rate,
        "unassigned_people": unassigned_people
    })

# Sorted by building, then floor, then room number
@app.get("/rooms", response_class=HTMLResponse)
def rooms_page(request: Request, db: Session = Depends(get_db)):
    if not request.session.get("user"):
        return RedirectResponse(url="/login")
    rooms = db.query(models.Room).join(models.Floor).join(models.Building).order_by(
        models.Building.name,
        models.Floor.floor_number,
        models.Room.room_number
    ).all()
    people = db.query(models.Person).all()
    # Pop so the banner only shows once after a redirect
    flash = request.session.pop("flash", None)
    return templates.TemplateResponse("rooms.html", {
        "request": request,
        "rooms": rooms,
        "people": people,
        "flash": flash
    })

@app.get("/rooms/add", response_class=HTMLResponse)
def add_room_page(request: Request, db: Session = Depends(get_db)):
    if not request.session.get("user"):
        return RedirectResponse(url="/login")
    floors = db.query(models.Floor).all()
    return templates.TemplateResponse("add_room.html", {
        "request": request,
        "floors": floors
    })

@app.post("/rooms/add")
def add_room(
    request: Request,
    room_number: str = Form(...),
    name: str = Form(...),
    floor_id: int = Form(...),
    db: Session = Depends(get_db)
):
    if not request.session.get("user"):
        return RedirectResponse(url="/login")
    room = models.Room(room_number=room_number, name=name, floor_id=floor_id)
    db.add(room)
    db.commit()
    request.session["flash"] = "Room added successfully."
    return RedirectResponse(url="/rooms", status_code=302)

# person_id 0 from the dropdown means unassign - stores NULL in the database
@app.post("/rooms/{room_id}/assign")
def assign_person(
    room_id: int,
    request: Request,
    person_id: int = Form(...),
    db: Session = Depends(get_db)
):
    if not request.session.get("user"):
        return RedirectResponse(url="/login")
    room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    # If assigning someone, clear any room they're already in first
    if person_id != 0:
        previous = db.query(models.Room).filter(models.Room.person_id == person_id).first()
        if previous:
            previous.person_id = None
    room.person_id = person_id if person_id != 0 else None
    db.commit()
    request.session["flash"] = "Room assignment updated."
    return RedirectResponse(url="/rooms", status_code=302)

@app.post("/rooms/{room_id}/delete")
def delete_room(
    room_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    if not request.session.get("user"):
        return RedirectResponse(url="/login")
    room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    db.delete(room)
    db.commit()
    request.session["flash"] = "Room deleted."
    return RedirectResponse(url="/rooms", status_code=302)

@app.get("/people", response_class=HTMLResponse)
def people_page(request: Request, db: Session = Depends(get_db)):
    if not request.session.get("user"):
        return RedirectResponse(url="/login")
    people = db.query(models.Person).all()
    flash = request.session.pop("flash", None)
    return templates.TemplateResponse("people.html", {
        "request": request,
        "people": people,
        "flash": flash
    })

@app.post("/people/add")
def add_person(
    request: Request,
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db)
):
    if not request.session.get("user"):
        return RedirectResponse(url="/login")
    person = models.Person(first_name=first_name, last_name=last_name, email=email)
    db.add(person)
    db.commit()
    request.session["flash"] = "Person added successfully."
    return RedirectResponse(url="/people", status_code=302)

@app.post("/people/{person_id}/delete")
def delete_person(
    person_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    if not request.session.get("user"):
        return RedirectResponse(url="/login")
    person = db.query(models.Person).filter(models.Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    # Unassign from rooms first so the foreign key doesn't break
    for room in person.rooms:
        room.person_id = None
    db.delete(person)
    db.commit()
    request.session["flash"] = "Person removed."
    return RedirectResponse(url="/people", status_code=302)

@app.get("/people/{person_id}/edit", response_class=HTMLResponse)
def edit_person_page(person_id: int, request: Request, db: Session = Depends(get_db)):
    if not request.session.get("user"):
        return RedirectResponse(url="/login")
    person = db.query(models.Person).filter(models.Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    return templates.TemplateResponse("edit_person.html", {
        "request": request,
        "person": person
    })

@app.post("/people/{person_id}/edit")
def edit_person(
    person_id: int,
    request: Request,
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db)
):
    if not request.session.get("user"):
        return RedirectResponse(url="/login")
    person = db.query(models.Person).filter(models.Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    person.first_name = first_name
    person.last_name = last_name
    person.email = email
    db.commit()
    request.session["flash"] = "Changes saved."
    return RedirectResponse(url="/people", status_code=302)
