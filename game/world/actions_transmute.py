from __future__ import annotations
import random
from ..models import Result, Item

class ActionsTransmute:
    def place_on_table(self, obj: str) -> "Result":
        table = self.items.get("transmute_table")
        if not table or table.key not in self.room().items:
            return Result("Стол трансмутации недоступен здесь.")
        q = (obj or "").lower()
        if " on " in q:
            q = q.split(" on ")[0].strip()
        key = self._find_item_inventory(q)
        if not key:
            return Result("У вас нет такого предмета.")
        if table.properties.get("item_slot") is not None:
            return Result("Слот для предмета уже занят.")
        table.properties["item_slot"] = key
        self.player.inventory.remove(key)
        return Result(f"Вы кладёте {self.items[key].name} на Стол Трансмутации. Рунные линии тихо вспыхивают.")

    def apply_to_table(self, obj: str) -> "Result":
        table = self.items.get("transmute_table")
        if not table or table.key not in self.room().items:
            return Result("Стол трансмутации недоступен здесь.")
        q = (obj or "").lower()
        if " to " in q:
            q = q.split(" to ")[0].strip()
        key = self._find_item_inventory(q)
        if not key:
            return Result("У вас нет такого зелья.")
        if table.properties.get("potion_slot") is not None:
            return Result("Слот для зелья уже занят.")
        if "зелье" not in self.items[key].name.lower():
            return Result("Это не похоже на зелье.")
        table.properties["potion_slot"] = key
        self.player.inventory.remove(key)
        return Result(f"Вы помещаете {self.items[key].name} в углубление стола. Холодный туман стекает по рунам.")

    def transmute_action(self, obj: str) -> "Result":
        table = self.items.get("transmute_table")
        if not table or table.key not in self.room().items:
            return Result("Стол трансмутации недоступен здесь.")
        raw = (obj or "").strip()
        keyword = raw
        if "with" in raw:
            keyword = raw.split("with", 1)[1].strip()
        keyword = keyword.strip().strip('\"').strip("'").upper()
        item_key = table.properties.get("item_slot")
        potion_key = table.properties.get("potion_slot")
        if not item_key or not potion_key:
            return Result("Для трансмутации требуется предмет на столе и подходящее зелье.")
        success = (item_key == "rusty_dagger" and potion_key == "cleansing_potion" and keyword == "RENOVATIO FERRUM")
        table.properties["item_slot"] = None
        table.properties["potion_slot"] = None
        if success:
            steel_key = "steel_dagger"
            if steel_key not in self.items:
                self.items[steel_key] = Item(
                    key=steel_key,
                    name="Стальной кинжал",
                    portable=True,
                    description="Чистое, ровное лезвие с холодным блеском. Резонирует с рунами FERRUM."
                )
            if item_key in self.items:
                del self.items[item_key]
            if potion_key in self.items:
                del self.items[potion_key]
            self.player.inventory.append(steel_key)
            entry = "Формула RENOVATIO FERRUM: [Ржавый кинжал] + [Зелье очищения] → [Стальной кинжал]."
            self.add_journal(entry)
            return Result("Руны вспыхивают серебряным огнём! Ржавчина испаряется, металл перетекает в новую форму — предмет стал «Стальной кинжал». Успех! В ваш журнал добавлена запись: " + entry)
        else:
            destroyed = False
            if potion_key:
                destroyed = random.choice([True, False])
            if destroyed and item_key in self.items:
                del self.items[item_key]
                return Result("Резонанс не достигнут. Энергия рассеивается. Неправильное зелье разъедает предмет — он распадается в пыль.")
            return Result("Резонанс не достигнут. Энергия рассеивается.")