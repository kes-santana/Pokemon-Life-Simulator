from shared.errors import InstinctCompileError, LoadError
from typing import Callable
from pathlib import Path

from shared.program import ProgramLike
from world.creature import Creature
from world.species import make_species

# recibe un path y devuelve un ProgramLike
CompileFn = Callable[[Path], ProgramLike]

class CreatureLibrary:
    def __init__(self):
        self.species: dict[str, type[Creature]] = {}     # nombre -> CLASE
        self.errors: list[LoadError] = []

    def load(self, directory: Path, compile_fn: CompileFn) -> None:
        for path in sorted(directory.glob("*.ins")):
            try:
                program = self._load_file(path, compile_fn)
            except LoadError as e:
                if e.path is None:
                    e.path = path
                self.errors.append(e)
                continue

            if program.name in self.species:
                self.errors.append(LoadError(
                    f"ya existe una especie llamada '{program.name}'", path))
                continue
            self.species[program.name] = make_species(program)   # <- aquí se crea la clase


    def names(self) -> list[str]:
        """devuelve los nombres de las especies cargadas"""
        return sorted(self.species)

    def spawn(self, species_name: str, health: int | None = None) -> Creature:
        """crea una criatura de la especie indicada"""
        return self.species[species_name](health)         # instancia de la clase

    @staticmethod
    def _load_file(path: Path, compile_fn: CompileFn) -> ProgramLike:
        try:
            return compile_fn(path)
        except OSError as e:
            raise LoadError(f"no se pudo leer el archivo ({e.strerror})", path)