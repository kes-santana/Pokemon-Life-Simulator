from actions.base import Action


class Reproduce(Action):
    """crea una cría de la misma especie en la casilla adyacente (dx, dy)."""

    name = "reproduce"
    arity = 3
    consumes_turn = True

    def __init__(self, dx, dy, health, line: int | None = None):
        super().__init__(line=line)
        self.dx = self._require_dir(dx, "dx")
        self.dy = self._require_dir(dy, "dy")
        self.health = self._require_int(health, "health")

    def apply(self, creature, sim) -> None:
        # la madre necesita mas de 'health' puntos (y una cría con vida <= 0 no tiene sentido)
        if self.health <= 0 or creature.health <= self.health:
            return                          # aborto natural
        # spawn comprueba mapa, ocupante y terreno pisable y la cría nace ya, pero juega el tick siguiente
        if sim.spawn(type(creature), creature.x + self.dx, creature.y + self.dy, self.health):
            creature.receive_hit(self.health)    # la madre recibe golpe solo si nació