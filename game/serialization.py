from __future__ import annotations
from dataclasses import asdict
from typing import Dict

from .models import Mixture, Item, Room, Player, Result
from .environment import Environment

def serialize_world(world) -> dict:
    return world.to_dict()

def deserialize_world(data: dict):
    # Rooms
    rooms = {}
    for k, v in data["rooms"].items():
        rooms[k] = Room(**v)
    # Items
    items = {}
    for k, v in data["items"].items():
        items[k] = Item(**v)
    # Player
    location = rooms[data["player"]["location"]]
    player = Player(location=location, inventory=data["player"]["inventory"], journal=data["player"].get("journal", []))
    # Mixture and env
    mdata = data["mixture"]
    mixture = Mixture(**mdata)
    env = Environment(**data["env"])
    from .world import World
    return World(rooms=rooms, items=items, player=player, mixture=mixture, env=env)