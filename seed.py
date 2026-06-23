from database import SessionLocal, engine
import models

# Create all tables first
models.Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Pre-populate buildings - Dan said we can do this
building1 = models.Building(name="AMS Headquarters", address="695 US Highway 46, Fairfield NJ")
building2 = models.Building(name="Client Building A", address="123 Main Street, Newark NJ")
db.add_all([building1, building2])
db.commit()

# Add floors to each building
floor1 = models.Floor(floor_number=1, building_id=building1.id)
floor2 = models.Floor(floor_number=2, building_id=building1.id)
floor3 = models.Floor(floor_number=4, building_id=building1.id)
floor4 = models.Floor(floor_number=1, building_id=building2.id)
floor5 = models.Floor(floor_number=2, building_id=building2.id)
db.add_all([floor1, floor2, floor3, floor4, floor5])
db.commit()

# Pre-populate people
people = [
    models.Person(first_name="Dan", last_name="Lorenz", email="dan.lorenz@amsworkplace.com"),
    models.Person(first_name="Marc", last_name="Pfister", email="marc.pfister@amsworkplace.com"),
    models.Person(first_name="John", last_name="Smith", email="john.smith@amsworkplace.com"),
    models.Person(first_name="Sarah", last_name="Johnson", email="sarah.johnson@amsworkplace.com"),
    models.Person(first_name="Mike", last_name="Davis", email="mike.davis@amsworkplace.com"),
]
db.add_all(people)
db.commit()

# Add rooms - pre-populated as Dan suggested
rooms = [
    models.Room(room_number="407", name="Executive Suite", floor_id=floor3.id, person_id=1),
    models.Room(room_number="401", name="Innovation Lab", floor_id=floor3.id, person_id=2),
    models.Room(room_number="402", name="Conference Room A", floor_id=floor3.id, person_id=None),
    models.Room(room_number="403", name="Server Room", floor_id=floor3.id, person_id=None),
    models.Room(room_number="201", name="Open Office", floor_id=floor2.id, person_id=3),
    models.Room(room_number="202", name="Meeting Room B", floor_id=floor2.id, person_id=None),
    models.Room(room_number="101", name="Reception", floor_id=floor1.id, person_id=4),
    models.Room(room_number="102", name="Lobby Office", floor_id=floor1.id, person_id=5),
    models.Room(room_number="101", name="Client Reception", floor_id=floor4.id, person_id=None),
    models.Room(room_number="201", name="Client Conference", floor_id=floor5.id, person_id=None),
]
db.add_all(rooms)
db.commit()
db.close()

print("Database seeded successfully!")