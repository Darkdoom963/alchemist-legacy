from __future__ import annotations
from dataclasses import dataclass
import random

@dataclass
class Environment:
    # Living lab effects
    fumes: int = 0          # Испарения
    symbiotes: int = 0      # Симбиоты (полезные микроорганизмы)
    mood: int = 0           # Неуловимое 'настроение' лаборатории

    def tick(self, world: "World") -> str:
        # Environmental drift and reaction to actions
        drift = random.choice([-1, 0, 1])
        self.fumes = max(0, min(100, self.fumes + drift))
        self.symbiotes = max(0, min(100, self.symbiotes + (1 if world.mixture.purity > 60 else -1)))
        self.mood = max(-10, min(10, self.mood + drift))

        # Effects on mixture
        msg_parts = []
        if self.fumes > 40:
            world.mixture.stability -= 1
            msg_parts.append("Легкая пелена испарений делает смесь менее устойчивой (-1 S).")
        if self.symbiotes > 50 and world.mixture.purity >= 50:
            world.mixture.purity += 1
            msg_parts.append("Симбиоты очищают раствор (+1 C).")
        world.mixture.clamp()

        # Lunar Ivy behavior in Old Lab
        if "old_lab" in world.rooms and "lunar_ivy" in world.items:
            lab = world.rooms["old_lab"]
            mercury = lab.vapors.get('ртутные испарения', 0)
            ether = lab.vapors.get('эфир жизни', 0)
            ivy = world.items["lunar_ivy"]
            # Update state flags
            ivy.properties["poisoned"] = 1 if mercury > 50 else 0
            ivy.properties["blooming"] = 1 if ether > 0 else 0
            # Produce Lunar Dew if blooming
            if ivy.properties["blooming"]:
                dew_key = "lunar_dew"
                if dew_key not in world.items:
                    from .models import Item
                    world.items[dew_key] = Item(
                        key=dew_key,
                        name="Лунная роса",
                        portable=True,
                        description="Холодные мерцающие капли, собранные с лунного плюща."
                    )
                # Limit number of dew drops in room to avoid flooding
                dew_count = sum(1 for k in lab.items if k == dew_key)
                if dew_count < 3:
                    lab.items.append(dew_key)

        return " ".join(msg_parts)