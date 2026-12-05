from actions.attack import Attack


class Consume(Attack):
    """es igual a attack, y además la criatura gana heal de vida sin tope."""

    name = "consume"
    arity = 4
    consumes_turn = True

    def __init__(self, dx, dy, damage, heal, line: int | None = None):
        super().__init__(dx, dy, damage, line=line)
        self.heal = self._require_int(heal, "heal")

    def apply(self, creature, sim) -> None:
        if self._strike(creature, sim):    # sin objetivo no hay nada que consumir
            creature.gain(self.heal)