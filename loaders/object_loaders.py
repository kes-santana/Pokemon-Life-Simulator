from pathlib import Path
from loaders.key_values import *
from world.world_object import ObjectType

KEYS = {"object", "char", "resource_max"}

def load_object(path: Path) -> ObjectType:
    fields = parse_key_values(path, KEYS)
    check_header(fields, "object", path)
    require_all(fields, KEYS, path)
    return ObjectType(
        name=get_name(fields, "object", path),
        char=get_char(fields, path),
        resource_max=get_int(fields, "resource_max", path, minimum=1),
    )