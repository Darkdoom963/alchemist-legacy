from __future__ import annotations
from ..models import Result, Item

class ActionsCauldron:
    def cauldron_heat(self, obj: str) -> "Result":
        c = self.items.get("cauldron")
        if not c:
            return Result("Котел не найден.")
        cp = c.properties
        cp["potential"] = cp.get("potential", 0) + 15
        cp["stability"] = cp.get("stability", 100) - 10
        self.mixture.potential += 15; self.mixture.stability -= 10; self.mixture.clamp()
        return Result("Вы раздуваете угли. Смесь в котле начинает пузыриться, её потенциал растёт (+15), стабильность падает (-10).")

    def cauldron_cool(self, obj: str) -> "Result":
        c = self.items.get("cauldron")
        if not c:
            return Result("Котел не найден.")
        cp = c.properties
        cp["potential"] = cp.get("potential", 0) - 10
        cp["stability"] = cp.get("stability", 100) + 5
        self.mixture.potential -= 10; self.mixture.stability += 5; self.mixture.clamp()
        return Result("Вы притушаете жар и обдуваете стенки. Потенциал снижается (-10), стабильность укрепляется (+5).")

    def cauldron_stir(self, obj: str) -> "Result":
        c = self.items.get("cauldron")
        if not c:
            return Result("Котел не найден.")
        fast = obj and (("fast" in obj.lower()) or ("быстро" in obj.lower()))
        cp = c.properties
        cp["purity"] = cp.get("purity", 100) + 10
        self.mixture.purity += 10
        if fast:
            cp["stability"] = cp.get("stability", 100) - 5
            self.mixture.stability -= 5
            self.mixture.clamp()
            return Result("Вы быстро взбалтываете смесь. Чистота повышается (+10), но смесь теряет устойчивость (-5).")
        self.mixture.clamp()
        return Result("Вы размеренно помешиваете ложкой. Раствор светлеет — чистота повышается (+10).")

    def cauldron_whisper(self, obj: str) -> "Result":
        c = self.items.get("cauldron")
        if not c:
            return Result("Котел не найден.")
        word = (obj or "").strip().lower()
        base = "Вы склоняетесь над котлом и шепчете слово силы..."
        cp = c.properties
        if word == "покой":
            cp["stability"] = cp.get("stability", 100) + 5
            self.mixture.stability += 5
            self.mixture.clamp()
            return Result(f"{base} Смесь успокаивается: стабильность мягко растёт (+5).")
        if word == "ярость":
            cp["potential"] = cp.get("potential", 0) + 5
            self.mixture.potential += 5
            self.mixture.clamp()
            return Result(f"{base} Внутри вспыхивает искра: потенциал тихо увеличивается (+5).")
        return Result(f"{base} Эхо гаснет без ответа. Ничего не происходит.")

    def cauldron_status(self, obj: str) -> "Result":
        c = self.items.get("cauldron")
        if not c:
            return Result("Котел не найден.")
        cp = c.properties
        potential = int(cp.get("potential", 0))
        stability = int(cp.get("stability", 100))
        purity = int(cp.get("purity", 100))

        parts = []
        if potential >= 70:
            parts.append("Смесь ярко светится и пышет жаром.")
        if stability <= 30:
            parts.append("Смесь нестабильна, пузырится и грозит выплеснуться.")
        if purity >= 85:
            parts.append("Жидкость прозрачна, как слеза.")
        if purity <= 35:
            parts.append("Смесь мутная и темная, с комками.")
        if not parts:
            parts.append("Смесь ведёт себя спокойно, без явных признаков.")

        return Result(" ".join(parts))

    def finish_brewing(self, obj: str) -> "Result":
        c = self.items.get("cauldron")
        if not c:
            return Result("Котел не найден.")
        cp = c.properties
        potential = int(cp.get("potential", 0))
        stability = int(cp.get("stability", 100))
        purity = int(cp.get("purity", 100))

        messages = []

        if potential > 80 and stability > 60 and purity > 90:
            key = "levitation_potion"
            self.items[key] = Item(
                key=key,
                name="Зелье легкой левитации",
                portable=True,
                description="Бледно-зелёное свечение; пузырьки тянутся вверх."
            )
            self.player.inventory.append(key)
            messages.append("**Вы открыли рецепт: Зелье легкой левитации!**")
            r = self.room(); r.vapors['ртутные испарения'] = r.vapors.get('ртутные испарения', 0) + 10
            entry = "Зелье легкой левитации = (Огненная соль + ...) при высоком Потенциале и Чистоте."
            self.add_journal(entry)
            messages.append("Успех! В ваш журнал добавлена запись: " + entry)
        elif stability < 10:
            self.env.fumes = min(100, self.env.fumes + 20)
            self.env.mood = max(-10, self.env.mood - 3)
            debris_key = "charred_shards"
            if debris_key not in self.items:
                self.items[debris_key] = Item(
                    key=debris_key,
                    name="Обгорелые осколки",
                    portable=False,
                    description="Острые фрагменты стекла вокруг котла."
                )
            if debris_key not in self.room().items:
                self.room().items.append(debris_key)
            messages.append("Котел взрывается! Грохот, клуб едких паров, пол усыпан осколками. Вам неприятно, лаборатория злится.")
            r = self.room(); r.vapors['пыльца хаоса'] = r.vapors.get('пыльца хаоса', 0) + 20
        elif purity < 30:
            sludge_key = "mud_sludge"
            self.items[sludge_key] = Item(
                key=sludge_key,
                name="Грязная жижа",
                portable=True,
                description="Тёмная вязкая масса, пахнет гарью. Результат нестабилен."
            )
            self.player.inventory.append(sludge_key)
            messages.append("Вы получаете «Грязная жижа». Результат нестабилен.")
        else:
            messages.append("Вы завершаете варку. Результат распадается и не сохраняется.")

        cp["potential"] = 0
        cp["stability"] = 100
        cp["purity"] = 100
        c.ingredients_inside.clear()

        return Result(" ".join(messages))