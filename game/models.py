from __future__ import annotations
from dataclasses import dataclass, asdict, field
from typing import Dict, List, Optional, Tuple

@dataclass
class Mixture:
    potential: int = 10     # Потенциал (энергетическая емкость)
    stability: int = 50     # Стабильность (устойчивость к изменениям)
    purity: int = 40        # Чистота (свобода от примесей)

    def clamp(self):
        self.potential = max(0, min(100, self.potential))
        self.stability = max(0, min(100, self.stability))
        self.purity = max(0, min(100, self.purity))

    def add_ingredient(self, potency: int, volatility: int, impurity: int) -> str:
        # Trade-offs: potency raises potential, volatility lowers stability, impurity lowers purity
        self.potential += potency
        self.stability -= max(0, volatility)
        self.purity -= max(0, impurity)
        self.clamp()
        return f"Вы добавили реагент: +Потенциал {potency}, -Стабильность {volatility}, -Чистота {impurity}."

    def heat(self, intensity: int = 10) -> str:
        # Heating tends to increase potential, decrease stability, slightly purify via volatilization
        self.potential += intensity
        self.stability -= int(intensity * 0.8)
        self.purity += int(intensity * 0.2)
        self.clamp()
        return f"Нагрев усиливает смесь. Потенциал +{intensity}, Стабильность -{int(intensity*0.8)}, Чистота +{int(intensity*0.2)}."

    def cool(self, intensity: int = 10) -> str:
        # Cooling stabilizes, but may reduce potential
        self.potential -= int(intensity * 0.4)
        self.stability += int(intensity * 1.0)
        self.purity += int(intensity * 0.1)
        self.clamp()
        return f"Охлаждение успокаивает смесь. Потенциал -{int(intensity*0.4)}, Стабильность +{intensity}, Чистота +{int(intensity*0.1)}."

    def filter(self, rigor: int = 10) -> str:
        # Filtration raises purity, slightly drops potential and stability
        self.purity += rigor
        self.potential -= int(rigor * 0.3)
        self.stability -= int(rigor * 0.2)
        self.clamp()
        return f"Фильтрация очищает. Чистота +{rigor}, Потенциал -{int(rigor*0.3)}, Стабильность -{int(rigor*0.2)}."

    def mix(self, vigor: int = 8) -> str:
        # Mixing evens out - minor boost to stability, small loss to purity due to aeration
        self.stability += int(vigor * 0.6)
        self.purity -= int(vigor * 0.3)
        self.potential += int(vigor * 0.2)
        self.clamp()
        return "Вы тщательно перемешали смесь, слегка уравновесив параметры."

    def evaporate(self, rate: int = 8) -> str:
        # Evaporation reduces volume impurities (raise purity), but raises volatility (lower stability)
        self.purity += int(rate * 0.8)
        self.stability -= int(rate * 0.6)
        self.potential += int(rate * 0.2)
        self.clamp()
        return "Испарение уносит лишнее, но делает смесь капризнее."

@dataclass
class Item:
    key: str
    name: str
    portable: bool = True
    opened: bool = False
    properties: Dict[str, int] = field(default_factory=dict)
    description: str = ""
    ingredients_inside: List[str] = field(default_factory=list)

    def describe(self) -> str:
        suffix = ""
        if self.opened:
            suffix = " (открыто)"
        return f"{self.name}{suffix}. {self.description}".strip()

@dataclass
class Room:
    key: str
    name: str
    description: str
    items: List[str] = field(default_factory=list)
    exits: Dict[str, str] = field(default_factory=dict)
    vapors: Dict[str, int] = field(default_factory=dict)

@dataclass
class Player:
    location: Room
    inventory: List[str] = field(default_factory=list)
    journal: List[str] = field(default_factory=list)

@dataclass
class Result:
    message: str