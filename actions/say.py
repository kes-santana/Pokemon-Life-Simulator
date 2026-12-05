from actions.base import Action


class Say(Action):
    """emite un mensaje/log de la criatura sin consumir su turno."""

    name = "say"
    arity = 1
    consumes_turn = False

    def __init__(self, value, line: int | None = None):
        super().__init__(line=line)
        self.value = value

    def apply(self, creature, sim) -> None:
        sim.log(f"[{creature.name} ({creature.x}, {creature.y})]: {self.value}")