from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

# Building sits at the top - floors and rooms all connect back up here
class Building(Base):
    __tablename__ = "buildings"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)      # e.g. "AMS HQ"
    address = Column(String)

    # building.floors gets me every floor in this building automatically
    floors = relationship("Floor", back_populates="building")


# Each floor belongs to one building
class Floor(Base):
    __tablename__ = "floors"

    id = Column(Integer, primary_key=True, index=True)
    floor_number = Column(Integer, nullable=False)

    building_id = Column(Integer, ForeignKey("buildings.id"))  # points up to its building

    building = relationship("Building", back_populates="floors")
    rooms = relationship("Room", back_populates="floor")


# A person is someone who can be assigned to a room
class Person(Base):
    __tablename__ = "people"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String)

    # person.rooms tells me what room they're currently in
    rooms = relationship("Room", back_populates="person")


# Room is the core of what this app does - it knows its floor and who's assigned to it
class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String, nullable=False)  # e.g. "407", "Conference A"
    name = Column(String)

    floor_id = Column(Integer, ForeignKey("floors.id"))
    person_id = Column(Integer, ForeignKey("people.id"), nullable=True)  # NULL means the room is empty

    floor = relationship("Floor", back_populates="rooms")
    person = relationship("Person", back_populates="rooms")
