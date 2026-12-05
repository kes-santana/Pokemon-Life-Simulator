#responde lo que el AST pregunta (interprete de preguntas) durante 
# un turno de una criatura, responde lo que el AST pregunta 

from shared.context import Context
from shared.catalog import Catalog
from shared.errors import InstinctRuntimeError
from simulation.nearby_scan import NearbyScan, scan_nearby
from world.creature import Creature
from world.world import World


class TurnContext(Context):
    """Puente entre el AST y el mundo. Se crea una vez por turno de cada criatura, así siempre refleja el estado actual."""

    def __init__(self, creature: Creature, world: World, catalog: Catalog, sim):
        self.creature = creature
        self.world = world
        self.catalog = catalog
        self.sim = sim                           # tick, rng, rugidos, log, spawn
        self._nearby: NearbyScan | None = None   # caché del escaneo (solo este turno)

    # lo que usan las percepciones

    def nearby(self) -> NearbyScan:
        """Escaneo de 'lo cercano': se calcula una sola vez por turno, al pedirlo."""
        if self._nearby is None:
            self._nearby = scan_nearby(self.world, self.creature)
        return self._nearby

    # lo que implementa el Context (lo que llama el AST)

    def lookup(self, name: str, line: int):
        """Resuelve un nombre en este orden: constante, percepción, variable propia."""
        if self.catalog.has_constant(name):
            return self.catalog.get_constant(name)
        if self.catalog.has_perception(name):
            return self.catalog.get_perception(name).read(self)
        if self.creature.has_variable(name):
            return self.creature.get_variable(name)
        raise InstinctRuntimeError(f"variable '{name}' leída antes de asignarse", line)

    def assign(self, name: str, value, line: int) -> None:
        # el compilador rechaza asignar a percepciones o constantes pero por si acaso
        if self.catalog.is_readonly(name):
            raise InstinctRuntimeError(f"no se puede asignar a '{name}'", line)
        self.creature.set_variable(name, value)

    def jump(self, label: str) -> None:
        self.creature.jump_to(label)

    def call(self, name: str, args: list, line: int):
        """Funciones reservadas: see(x, y), name(x, y)..."""
        return self.catalog.get_function(name).call(self, args, line)

    def make_action(self, name: str, args: list, line: int):
        """Construye la acción con argumentos ya evaluados. La propia acción
        valida sus argumentos y lanza InstinctRuntimeError con la línea."""
        action_cls = self.catalog.get_action(name)
        if len(args) != action_cls.arity:
            raise InstinctRuntimeError(
                f"{name} espera {action_cls.arity} argumentos, recibió {len(args)}", line)
        return action_cls(*args, line=line)