# loaders/map_loader.py
from pathlib import Path

from shared.errors import LoadError
from loaders.library import TileLibrary
from world.cell import Cell
from world.terrain import Terrain
from world.world_object import WorldObject
from world.world import World

#load_map: convierte un archivo en un World. Valida nombre, largo uniforme de filas y caracteres conocidos, siempre con número de línea.
def load_map(path: Path, library: TileLibrary) -> World:
    """Lee un .map y devuelve un World nuevo."""
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except OSError as e:
        raise LoadError(f"no se pudo leer el archivo ({e.strerror})", path)

    if not library.terrains:
        raise LoadError("no hay ningún terreno cargado", path)

    # ignora líneas vacías al final del archivo
    while lines and not lines[-1].strip():
        lines.pop()

    if len(lines) < 2:
        raise LoadError("el mapa necesita un nombre y al menos una fila", path)

    name = lines[0].strip()
    if not name:
        raise LoadError("la primera línea debe ser el nombre del mapa", path, 1)

    width = len(lines[1])
    grid: list[list[Cell]] = []

    # las filas empiezan en la línea 2 del archivo
    for number, row in enumerate(lines[1:], start=2):
        if len(row) != width:
            raise LoadError(
                f"la fila tiene {len(row)} casillas y se esperaban {width}",
                path, number)
        grid.append([_build_cell(char, library, path, number) for char in row])

    return World(name, grid)

#_build_cell: decide qué casilla crear según el char.
def _build_cell(char: str, library: TileLibrary, path: Path, line: int) -> Cell:
    if char in library.terrains:
        return Cell(library.new_terrain(char))

    if char in library.objects:
        cell = Cell(library.new_terrain(library.default_char))   # objeto sobre el terreno por defecto
        cell.place(WorldObject(library.objects[char]))
        return cell

    raise LoadError(
        f"el char '{char}' no lo declara ningún terreno ni objeto", path, line)

#load_maps: recorre la carpeta maps/, intenta cargar cada archivo y separa los válidos de los errores. Así un mapa roto no impide usar los demás
def load_maps(directory: Path, library: TileLibrary) -> tuple[dict[str, Path], list[LoadError]]:
    """Valida todos los .map de una carpeta sin tumbar la app.
    Devuelve {nombre del mapa: ruta} de los válidos y la lista de errores (para el log)."""
    available: dict[str, Path] = {}
    errors: list[LoadError] = []
    for path in sorted(directory.glob("*.map")):
        try:
            world = load_map(path, library)
        except LoadError as e:
            errors.append(e)
            continue
        available[world.name] = path
    return available, errors