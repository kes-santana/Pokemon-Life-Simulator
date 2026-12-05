# loaders/library.py
from pathlib import Path
from shared.errors import LoadError
from loaders.terrain_loaders import load_terrain
from loaders.object_loaders import load_object
from world.terrain import Terrain, TerrainType
from world.terrain_factory import make_terrain_class
from world.world_object import ObjectType


class TileLibrary:
    """Terrenos y objetos cargados, indexados por su char."""

    def __init__(self):
        self.terrains: dict[str, TerrainType] = {}
        self.terrain_classes: dict[str, type[Terrain]] = {}   # char de clase generada
        self.objects: dict[str, ObjectType] = {}
        self.errors: list[LoadError] = []        # van al log de la app

    def load(self, terrains_dir: Path, objects_dir: Path) -> None:
        for path, kind in self._read_dir(terrains_dir, "*.te", load_terrain):
            self.terrains[kind.char] = kind
            self.terrain_classes[kind.char] = make_terrain_class(kind)

        for path, kind in self._read_dir(objects_dir, "*.ob", load_object):
            self.objects[kind.char] = kind

    def _read_dir(self, directory: Path, pattern: str, loader):
        """Carga cada archivo; los rotos o con char repetido van a errors."""
        for path in sorted(directory.glob(pattern)):
            try:
                kind = loader(path)
            except LoadError as e:
                self.errors.append(e)
                continue
            if kind.char in self.terrains or kind.char in self.objects:
                self.errors.append(LoadError(
                    f"el char '{kind.char}' ya lo usa otro terreno u objeto", path))
                continue
            yield path, kind
            
    def new_terrain(self, char: str) -> Terrain:
        """Crea el terreno de una casilla con la clase generada para ese char."""
        return self.terrain_classes[char](self.terrains[char])

    @property
    def default_char(self) -> str:
        """'El primer terreno declarado': el primero cargado."""
        return next(iter(self.terrains))