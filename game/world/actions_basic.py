from __future__ import annotations
from typing import Optional
from ..models import Item, Result

class ActionsBasic:
    def inspect(self, obj: str) -> "Result":
        if not obj:
            return Result(self.look())
        item_key = self._find_item_nearby(obj)
        if item_key:
            if item_key == "lunar_ivy":
                r = self.room()
                mercury = r.vapors.get('ртутные испарения', 0)
                ether = r.vapors.get('эфир жизни', 0)
                if mercury > 50:
                    return Result("Листья лунного плюща пожелтели и выглядят поникшими. Похоже, он отравлен.")
                elif ether > 0:
                    return Result("Лунный плющ покрыт бледными цветками. На краях листьев собираются капли Лунной росы.")
                else:
                    return Result(self.items[item_key].describe())
            return Result(self.items[item_key].describe())
        return Result("Не вижу такого здесь.")

    def take(self, obj: str) -> "Result":
        key = self._find_item_nearby(obj)
        if not key:
            return Result("Здесь этого нет.")
        item = self.items[key]
        if not item.portable:
            return Result("Это неподъёмно или закреплено.")
        if key in self.player.inventory:
            return Result("У вас уже есть это.")
        if key in self.room().items:
            self.room().items.remove(key)
        self.player.inventory.append(key)
        return Result(f"Взято: {item.name}.")

    def drop(self, obj: str) -> "Result":
        key = self._find_item_inventory(obj)
        if not key:
            return Result("У вас этого нет.")
        self.player.inventory.remove(key)
        self.room().items.append(key)
        return Result(f"Вы положили: {self.items[key].name}.")

    def move(self, direction: str) -> "Result":
        if not direction:
            return Result("Куда идти?")
        r = self.room()
        if direction not in r.exits:
            return Result("Туда не пройти.")
        self.player.location = self.rooms[r.exits[direction]]
        return Result(self.look())

    def open_obj(self, obj: str) -> "Result":
        key = self._find_item_nearby(obj)
        if not key:
            return Result("Здесь этого нет.")
        item = self.items[key]
        if not hasattr(item, "opened"):
            return Result("Это не открывается.")
        if item.opened:
            return Result("Уже открыто.")
        item.opened = True
        if key == "cabinet":
            pass
        return Result("Открыто.")

    def close_obj(self, obj: str) -> "Result":
        key = self._find_item_nearby(obj)
        if not key:
            return Result("Здесь этого нет.")
        item = self.items[key]
        if not hasattr(item, "opened"):
            return Result("Это не закрывается.")
        if not item.opened:
            return Result("Уже закрыто.")
        item.opened = False
        return Result("Закрыто.")

    def add_to_mixture(self, obj: str) -> "Result":
        if not obj:
            return Result("Укажите, что добавить.")
        q = obj.lower()
        if "в котел" in q or "в котёл" in q or "в котел." in q:
            item_name = q.split("в")[0].strip()
            key = self._find_item_inventory(item_name)
            if not key:
                return Result("У вас нет такого ингредиента.")
            item = self.items[key]
            if not item.properties:
                return Result("Это не реагент.")
            cauldron = self.items.get("cauldron")
            if not cauldron:
                return Result("Котел отсутствует.")
            if key in self.player.inventory:
                self.player.inventory.remove(key)
            cauldron.ingredients_inside.append(key)
            props = item.properties
            p = int(props.get("affinity_potential", 0))
            s = int(props.get("affinity_stability", 0))
            c = int(props.get("affinity_purity", 0))
            cp = cauldron.properties
            cp["potential"] = cp.get("potential", 0) + p
            cp["stability"] = cp.get("stability", 100) + s
            cp["purity"] = cp.get("purity", 100) + c
            self.mixture.potential += p
            self.mixture.stability += s
            self.mixture.purity += c
            self.mixture.clamp()
            reaction = "Смесь шипит и меняет оттенок."
            self.env.fumes += 2
            return Result(f"*Вы добавили {item.name} в котел.* {reaction} Текущие значения: P{self.mixture.potential}/S{self.mixture.stability}/C{self.mixture.purity}.")
        key = self._find_item_inventory(obj) or self._find_item_nearby(obj)
        if not key:
            return Result("Нет такого реагента.")
        item = self.items[key]
        if not item.properties:
            return Result("Это не реагент.")
        props = item.properties
        if ("affinity_potential" in props) or ("affinity_stability" in props) or ("affinity_purity" in props):
            p = int(props.get("affinity_potential", 0)); s = int(props.get("affinity_stability", 0)); c = int(props.get("affinity_purity", 0))
            self.mixture.potential += p; self.mixture.stability += s; self.mixture.purity += c; self.mixture.clamp()
            msg = f"Вы добавили {item.name}: ΔПотенциал {p}, ΔСтабильность {s}, ΔЧистота {c}."
        else:
            msg = self.mixture.add_ingredient(
                potency=props.get("potency", 0),
                volatility=props.get("volatility", 0),
                impurity=props.get("impurity", 0),
            )
        if key in self.player.inventory:
            self.player.inventory.remove(key)
        if key in self.room().items:
            self.room().items.remove(key)
        self.env.fumes += 2
        return Result(msg + f" Текущие значения: P{self.mixture.potential}/S{self.mixture.stability}/C{self.mixture.purity}.")

    def heat(self, obj: str) -> "Result":
        msg = self.mixture.heat(10)
        self.env.fumes += 3
        return Result(msg)

    def cool(self, obj: str) -> "Result":
        msg = self.mixture.cool(10)
        self.env.mood += 1
        return Result(msg)

    def filter(self, obj: str) -> "Result":
        msg = self.mixture.filter(10)
        self.env.symbiotes = max(0, self.env.symbiotes - 1)
        return Result(msg)

    def mix(self, obj: str) -> "Result":
        return Result(self.mixture.mix(8))

    def evaporate(self, obj: str) -> "Result":
        return Result(self.mixture.evaporate(8))

    def ventilate(self, obj: str) -> "Result":
        r = self.room()
        for k in list(r.vapors.keys()):
            r.vapors[k] = 0
        return Result("Вы распахиваете окно и запускаете древний вентиль. Потоки свежего воздуха сметают испарения — атмосфера очищается.")

    def harvest(self, obj: str) -> "Result":
        target = (obj or "").strip().lower()
        if not target or ("лунный плющ" not in target and "lunar" not in target and "ivy" not in target):
            return Result("Что вы хотите собрать?")
        ivy = self.items.get("lunar_ivy")
        if not ivy:
            return Result("Плющ не найден.")
        r = self.room()
        blooming = bool(ivy.properties.get("blooming", 0)) or r.vapors.get("эфир жизни", 0) > 0
        if not blooming:
            return Result("Лунный плющ сейчас не цветёт. Собрать нечего.")
        dew_key = "lunar_dew"
        if dew_key not in self.items:
            self.items[dew_key] = Item(
                key=dew_key,
                name="Лунная роса",
                portable=True,
                description="Холодные мерцающие капли, собранные с лунного плюща."
            )
        if dew_key in r.items:
            r.items.remove(dew_key)
        self.player.inventory.append(dew_key)
        return Result("Вы аккуратно собираете каплю Лунной росы и убираете её в сумку.")

    def research(self, obj: str) -> "Result":
        m = self.mixture
        hints = []
        if m.potential < 30:
            hints.append("Потенциал низкий: добавьте A или нагрейте осторожно.")
        if m.stability < 40:
            hints.append("Стабильность хрупка: охладите или добавьте немного B.")
        if m.purity < 50:
            hints.append("Чистота недостаточна: профильтруйте или добавьте C.")
        if not hints:
            hints.append("Смесь в сбалансированном состоянии. Осторожно двигайтесь дальше.")
        return Result("Исследование: " + " ".join(hints))

    def player_inventory(self) -> str:
        if not self.player.inventory:
            return "Ваши руки пусты."
        names = [self.items[k].name for k in self.player.inventory]
        return "У вас: " + ", ".join(names) + "."

    def mixture_state(self) -> str:
        m = self.mixture
        return f"Смесь — Потенциал: {m.potential}, Стабильность: {m.stability}, Чистота: {m.purity}."

    def wait_tick(self) -> "Result":
        msg = self.environment_tick()
        return Result("Вы выжидаете. " + (msg or "Ничего не происходит."))