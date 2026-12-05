import random
from dataclasses import dataclass

from shared.errors import InstinctRuntimeError
from shared.catalog import Catalog
from simulation.turn_context import TurnContext
from world.creature import Creature
from world.world import World

MAX_LINES_PER_TURN = 100


@dataclass(frozen=True)
class Roar:
    source: Creature
    x: int
    y: int
    text: str


class Simulation:
    """reloj del mundo"""

    def __init__(self, world: World, catalog: Catalog, seed: int | None = None):
        self.world = world
        self.catalog = catalog
        self.seed = seed if seed is not None else random.randrange(2**32)
        self.rng = random.Random(self.seed)      # ÚNICA fuente de azar (random y orden de turnos)
        self.tick = 0
        self.logs: list[str] = []                # la UI puede leerlo

        self._roars_now: list[Roar] = []         # rugidos de este tick
        self._roars_last: list[Roar] = []        # rugidos del tick anterior (los que se oyen)

    # ---------- servicios para acciones y percepciones ----------

    def log(self, message: str) -> None:
        self.logs.append(f"[tick {self.tick}] {message}")

    def spawn(self, species: type[Creature], x: int, y: int, health: int) -> bool:
        """Lo usa Reproduce. False = aborto natural (casilla inválida u ocupada)."""
        return self.world.place_creature(species(health), x, y)

    def emit_roar(self, creature: Creature, text) -> None:
        self._roars_now.append(Roar(creature, creature.x, creature.y, str(text)))

    def roars_heard_by(self, creature: Creature) -> list[Roar]:
        """Rugidos del tick anterior dentro del radio de visión (sin contar el propio)."""
        return [r for r in self._roars_last
                if r.source is not creature
                and World.distance(creature.x, creature.y, r.x, r.y) <= creature.vision]

    # un tick

    def step(self) -> None:
        # copia: las crías que nazcan en este tick no juegan hasta el siguiente
        order = self.world.creatures[:]
        self.rng.shuffle(order)

        for creature in order:
            if not creature.alive:               # pudo morir antes de su turno
                continue
            if creature.rest_one_turn():         # dormida por wait(n)
                continue
            self._run_turn(creature)

        self._apply_natural_laws()
        self._roars_last, self._roars_now = self._roars_now, []
        self.tick += 1

    def run(self, ticks: int) -> None:
        for _ in range(ticks):
            self.step()

    @property
    def extinct(self) -> bool:
        return not self.world.creatures

    # turno de una criatura

    def _run_turn(self, creature: Creature) -> None:
        ctx = TurnContext(creature, self.world, self.catalog, self)
        try:
            for _ in range(MAX_LINES_PER_TURN):
                statement = creature.fetch_statement()
                if statement is None:            # fin del archivo: sigue desde start: en el próximo turno
                    return
                action = statement.execute(ctx)  # un goto cambia el pc vía ctx.jump
                if action is None:
                    continue
                action.apply(creature, self)
                if action.consumes_turn:
                    return
            # 100 líneas sin acción: el turno termina como wait(1) (no duerme más)
        except InstinctRuntimeError as e:
            self.log(f"{creature.species_name} en ({creature.x},{creature.y}) muere: {e}")
            self.world.remove_creature(creature)     # el ictus

    # las leyes naturales 

    def _apply_natural_laws(self) -> None:
        world = self.world
        for creature in list(world.creatures):          # lo de -1 vida, +1 edad
            creature.age_one_tick()
        for creature in list(world.creatures):          # mueren
            if creature.should_die():
                world.remove_creature(creature)
        for cell in world.cells():                      # terrenos regeneran
            cell.terrain.regenerate()
        world.remove_depleted_objects()                 # objetos agotados desaparecen