from __future__ import annotations
from dataclasses import dataclass, asdict
import json
from typing import Optional

from .world import World
from .models import Result
from .serialization import serialize_world, deserialize_world

SAVE_KEY = "alchemists_legacy_save"


class GameEngine:
    def __init__(self):
        self.world: Optional[World] = None

    def start(self) -> str:
        self.world = World.bootstrap()
        return self.world.look()

    def status(self):
        # Minimal dict-like for JS
        w = self.world
        return SimpleNamespace(
            location=w.player.location.name,
            mixture=SimpleNamespace(
                potential=w.mixture.potential,
                stability=w.mixture.stability,
                purity=w.mixture.purity
            )
        )

    def handle(self, command: str) -> str:
        if not self.world:
            return "Игра не инициализирована. Перезапустите страницу."

        cmd = command.strip().lower()
        # Aliases
        if cmd in ("сохранить", "save"):
            return self._save()
        if cmd in ("загрузить", "load"):
            return self._load()
        if cmd in ("инвентарь", "инв"):
            return self.world.player_inventory()
        if cmd in ("состояние", "смесь", "параметры"):
            return self.world.mixture_state()
        if cmd in ("осмотреть", "осмотреться", "look"):
            return self.world.look()
        if cmd in ("ждать", "подождать", "wait"):
            res = self.world.wait_tick()
            return res.message

        # Verb-object parser: [verb] [object...]
        parts = cmd.split()
        if not parts:
            return "Введите команду. (помощь)"
        verb = parts[0]
        obj = " ".join(parts[1:]) if len(parts) > 1 else ""

        # Dispatch
        verbs = {
            "осмотреть": self.world.inspect,
            "взять": self.world.take,
            "положить": self.world.drop,
            "идти": self.world.move,
            "открыть": self.world.open_obj,
            "закрыть": self.world.close_obj,
            "добавить": self.world.add_to_mixture,
            "нагреть": self.world.heat,
            "охладить": self.world.cool,
            "фильтровать": self.world.filter,
            "смешать": self.world.mix,
            "исследовать": self.world.research,
            "испарить": self.world.evaporate,
            "heat": self.world.cauldron_heat,
            "cool": self.world.cauldron_cool,
            "stir": self.world.cauldron_stir,
            "whisper": self.world.cauldron_whisper,
            "finish": self.world.finish_brewing,
            "status": self.world.cauldron_status,
            "ventilate": self.world.ventilate,
            "harvest": self.world.harvest,
            "place": self.world.place_on_table,
            "apply": self.world.apply_to_table,
            "transmute": self.world.transmute_action,
            "journal": self.world.journal_view
        }
        if verb in verbs:
            res: Result = verbs[verb](obj)
            # Each action advances the living lab a tick
            self.world.environment_tick()
            return res.message

        if verb in ("помощь", "help", "help!"):
            return self.help_text()

        return "Неясная команда. Введите 'помощь' для списка действий."

    def help_text(self) -> str:
        return (
            "::Доступные команды:\n"
            "- осмотреть [предмет] | осмотреться\n"
            "- взять [предмет], положить [предмет]\n"
            "- идти [направление]\n"
            "- открыть/закрыть [объект]\n"
            "- добавить [ингредиент], смешать, фильтровать\n"
            "- нагреть, охладить, испарить, исследовать [цель]\n"
            "- ventilate (проветрить), harvest [лунный плющ]\n"
            "- place [предмет] on стол, apply [зелье] to стол\n"
            "- transmute with \"[Слово-Ключ]\"\n"
            "- journal (просмотреть записи журнала)\n"
            "- инвентарь, состояние, ждать, сохранить, загрузить\n"
            "- finish brewing\n"
        )

    def _save(self) -> str:
        try:
            data = json.dumps(serialize_world(self.world), ensure_ascii=False)
            ok = js_save(SAVE_KEY, data)  # provided from JS
            return "::Сохранено." if ok else "::Не удалось сохранить."
        except Exception as e:
            return f"::Ошибка сохранения: {e}"

    def _load(self) -> str:
        try:
            raw = js_load(SAVE_KEY)  # may be ""
            if not raw:
                return "::Сохранение не найдено."
            self.world = deserialize_world(json.loads(raw))
            return "::Игра загружена.\n" + self.world.look()
        except Exception as e:
            return f"::Ошибка загрузки: {e}"

class SimpleNamespace:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)