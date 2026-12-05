class Blocking:
    def can_walk(self) -> bool:
        return False


class Harmful:
    def on_enter(self, creature, world) -> None:
        creature.receive_hit(self.kind.extras["damage"])
        world.remove_if_dead(creature) 