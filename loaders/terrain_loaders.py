from pathlib import Path
from loaders.key_values import *
from world.terrain import TerrainType

KEYS = {"terrain", "char", "resource_max", "regen"}
OPTIONAL = {
    "walkable": lambda fields, path: get_bool(fields, "walkable", path),
    "damage":   lambda fields, path: get_int(fields, "damage", path, minimum=1),
} # anadir aqui las claves nuevas

def load_terrain(path: Path) -> TerrainType:
    fields = parse_key_values(path, KEYS | OPTIONAL.keys())
    check_header(fields, "terrain", path)
    require_all(fields, KEYS, path)

    extras = {key: read(fields, path)
              for key, read in OPTIONAL.items() if key in fields}

    return TerrainType(
        name=get_name(fields, "terrain", path),
        char=get_char(fields, path),
        resource_max=get_int(fields, "resource_max", path, minimum=1),
        regen=get_int(fields, "regen", path, minimum=0),
        extras=extras
    )
