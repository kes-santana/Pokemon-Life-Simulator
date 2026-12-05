from actions.base import Action


class Wait(Action):
    """hace que la criatura duerma durante al menos 1 turno ('n' turnos si n >= 1)."""

    name = "wait"
    arity = 1
    consumes_turn = True

    def __init__(self, turns, line: int | None = None):
        super().__init__(line=line)
        self.turns = self._require_int(turns, "turns")

    def apply(self, creature, sim) -> None:
        effective_turns = self.turns if self.turns >= 1 else 1
        creature.fall_asleep(effective_turns)