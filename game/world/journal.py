from __future__ import annotations
from ..models import Result

class JournalActions:
    def add_journal(self, entry: str):
        self.player.journal.append(entry)

    def journal_view(self, obj: str) -> "Result":
        if not self.player.journal:
            return Result("Журнал пуст.")
        lines = "\n".join([f"- {e}" for e in self.player.journal])
        return Result("Записи журнала:\n" + lines)