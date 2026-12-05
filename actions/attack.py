from actions.base import Action


class Attack(Action):
    """golpea lo que haya en la casilla adyacente (dx, dy). con (0, 0) el
    objetivo es el terreno bajo la propia criatura."""

    name = "attack"
    arity = 3
    consumes_turn = True

    def __init__(self, dx, dy, damage, line: int | None = None):
        super().__init__(line=line)
        self.dx = self._require_dir(dx, "dx")
        self.dy = self._require_dir(dy, "dy")
        self.damage = self._require_int(damage, "damage")

    def apply(self, creature, sim) -> None:
        self._strike(creature, sim)

    def _strike(self, creature, sim) -> bool:
        """aplica el golpe. devuelve False si no había objetivo ej fuera del mapa."""
        world = sim.world
        if self.dx == 0 and self.dy == 0:
            target = world.cell_at(creature.x, creature.y).terrain
        else:
            target = world.top_at(creature.x + self.dx, creature.y + self.dy)
        if target is None:
            return False
        target.receive_hit(self.damage)
        world.remove_if_dead(target)       # si era una criatura y murió, se quita en el acto
        return True