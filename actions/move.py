from actions.base import Action


class Move(Action):
    """avanza hasta 'speed' casillas en la dirección (dx, dy), una a una.
    se detiene antes de la primera casilla que no pueda pisar."""

    name = "move"
    arity = 3
    consumes_turn = True

    def __init__(self, dx, dy, speed, line: int | None = None):
        super().__init__(line=line)
        self.dx = self._require_dir(dx, "dx")
        self.dy = self._require_dir(dy, "dy")
        self.speed = self._require_int(speed, "speed")

    def apply(self, creature, sim) -> None:
        if self.speed <= 0 or (self.dx == 0 and self.dy == 0):
            return
        for _ in range(self.speed):
            if not sim.world.move_creature(creature, creature.x + self.dx, creature.y + self.dy):
                break
            if not creature.alive:         # murió en el camino x lava o algo
                break