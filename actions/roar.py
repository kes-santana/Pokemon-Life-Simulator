from actions.base import Action


class Roar(Action):
    """emite un rugido con un valor (int o str) que pueden percibir otras criaturas."""

    name = "roar"
    arity = 1
    consumes_turn = True

    def __init__(self, value, line: int | None = None):
        super().__init__(line=line)
        self.value = value

    def apply(self, creature, sim) -> None:
        sim.emit_roar(creature, self.value)