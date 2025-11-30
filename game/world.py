from __future__ import annotations
from dataclasses import dataclass, asdict, field
from typing import Dict, List, Optional, Tuple
import random

# Tombstone: removed dataclasses Mixture, Item, Room, Player, Result to game/models.py
# Tombstone: removed Environment to game/environment.py
# Tombstone: removed serialize_world and deserialize_world to game/serialization.py

from .models import Mixture, Item, Room, Player, Result
from .environment import Environment

@dataclass
class World:
    rooms: Dict[str, Room]
    items: Dict[str, Item]
    player: Player
    mixture: Mixture
    env: Environment

    @staticmethod
    def bootstrap() -> "World":
        # Items
        items = {
            "bench": Item(
                key="bench",
                name="Алхимический стол",
                portable=False,
                description="Затёртое дерево, пятна реактивов. На нём реторта и ступка."
            ),
            "cauldron": Item(
                key="cauldron",
                name="Котел",
                portable=False,
                description="Основной сосуд для варки и управления состояниями смеси.",
                properties={"potential": 0, "stability": 100, "purity": 100},
                ingredients_inside=[]
            ),
            "retort": Item(
                key="retort",
                name="Реторта",
                portable=True,
                description="Стекло мутное, но целое. Подходит для нагрева."
            ),
            "mortar": Item(
                key="mortar",
                name="Ступка с пестиком",
                portable=True,
                description="Следы измельчённых трав."
            ),
            "cabinet": Item(
                key="cabinet",
                name="Шкафчик с реагентами",
                portable=False,
                opened=False,
                description="Дверца тугая. Внутри виднеются флаконы."
            ),
            "sol_a": Item(
                key="sol_a",
                name="Флакон A (энергетический реагент)",
                portable=True,
                properties={"potency": 14, "volatility": 6, "impurity": 4},
                description="Янтарная жидкость с искрой."
            ),
            "sol_b": Item(
                key="sol_b",
                name="Флакон B (стабилизатор)",
                portable=True,
                properties={"potency": 4, "volatility": 1, "impurity": 2},
                description="Молочно-белый раствор."
            ),
            "sol_c": Item(
                key="sol_c",
                name="Флакон C (чистящий экстракт)",
                portable=True,
                properties={"potency": 2, "volatility": 3, "impurity": 0},
                description="Пахнет хвойной смолой."
            ),
            "fire_salt": Item(
                key="fire_salt",
                name="Огненная соль",
                portable=True,
                properties={"affinity_potential": 20, "affinity_stability": -10, "affinity_purity": 5},
                description="Красные, тёплые на ощупь кристаллы."
            ),
            "lunar_ivy": Item(
                key="lunar_ivy",
                name="Лунный плющ",
                portable=False,
                description="Серебристо-зелёные листья тянутся к свету. Похоже, он чувствует атмосферу комнаты.",
                properties={}
            ),
            "journal": Item(
                key="journal",
                name="Потрёпанный журнал",
                portable=True,
                description="Записи мастера: 'Не гоняйся за формулой — управляй состояниями.'"
            ),
            "transmute_table": Item(
                key="transmute_table",
                name="Стол Трансмутации",
                portable=False,
                description="Гладкий камень, инкрустированный рунами. На поверхности есть углубления для предмета и флакона.",
                properties={"item_slot": None, "potion_slot": None}
            ),
            "rune_ferrum": Item(
                key="rune_ferrum",
                name="Руна FERRUM",
                portable=True,
                description="Рунический корень с металлическим узором. Тяжеловат и холоден."
            ),
            "rune_lux": Item(
                key="rune_lux",
                name="Руна LUX",
                portable=True,
                description="Рунический корень, пульсирующий мягким светом. Лёгкий и тёплый."
            ),
            "rusty_dagger": Item(
                key="rusty_dagger",
                name="Ржавый кинжал",
                portable=True,
                description="Лезвие покрыто рыжей коростой, рукоять шаткая."
            ),
            "cleansing_potion": Item(
                key="cleansing_potion",
                name="Зелье очищения",
                portable=True,
                description="Мутно-голубой настой, излучающий мягкую очистительную силу."
            )
        }

        # Rooms
        lab = Room(
            key="old_lab",
            name="Старая лаборатория",
            description=(
                "Пыльная комната с высоким окном. В воздухе — тонкий запах эфирных паров.\n"
                "У стены — шкафчик, по центру — алхимический стол. На полу следы симбиотной плесени."
            ),
            items=["bench", "cauldron", "cabinet", "retort", "mortar", "journal", "lunar_ivy", "transmute_table"],
            exits={"север": "storage"},
            vapors={"ртутные испарения": 0, "пыльца хаоса": 0, "эфир жизни": 0}
        )
        storage = Room(
            key="storage",
            name="Кладовка",
            description="Тесная кладовая с пустыми банками и паутиной.",
            items=["sol_a", "sol_b", "sol_c", "rune_ferrum", "rune_lux", "rusty_dagger", "cleansing_potion"],
            exits={"юг": "old_lab"}
        )
        rooms = {lab.key: lab, storage.key: storage}

        player = Player(location=lab, inventory=["fire_salt"], journal=[])
        mixture = Mixture()
        env = Environment(fumes=15, symbiotes=30, mood=0)
        return World(rooms=rooms, items=items, player=player, mixture=mixture, env=env)

    # Serialization
    def to_dict(self):
        return {
            "rooms": {k: asdict(v) for k, v in self.rooms.items()},
            "items": {k: asdict(v) for k, v in self.items.items()},
            "player": {
                "location": self.player.location.key,
                "inventory": list(self.player.inventory),
                "journal": list(self.player.journal),
            },
            "mixture": asdict(self.mixture),
            "env": asdict(self.env),
        }

    # Gameplay utilities
    def room(self) -> Room:
        return self.rooms[self.player.location.key]

    def look(self) -> str:
        r = self.room()
        visible = []
        for it_key in r.items:
            item = self.items[it_key]
            visible.append(item.name)
        exits = ", ".join([f"{d} → {self.rooms[k].name}" for d, k in r.exits.items()])
        return (
            f"{r.name}\n{r.description}\n"
            f"Видно: {', '.join(visible) if visible else 'пусто.'}\n"
            f"Выходы: {exits if exits else 'нет'}"
        )

    def environment_tick(self) -> str:
        return self.env.tick(self)

    # Helpers
    def _find_item_nearby(self, query: str) -> Optional[str]:
        # search in room by substring of name
        q = query.lower()
        for key in self.room().items:
            if q in self.items[key].name.lower() or q in key:
                return key
        return None

    def _find_item_inventory(self, query: str) -> Optional[str]:
        q = query.lower()
        for key in self.player.inventory:
            if q in self.items[key].name.lower() or q in key:
                return key
        return None