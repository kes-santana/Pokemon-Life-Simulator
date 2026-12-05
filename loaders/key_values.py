from pathlib import Path
from shared.errors import LoadError

def parse_key_values(path: Path, allowed: set[str]) -> dict[str, tuple[str, int]]:
    """Lee un archivo 'clave valor' y devuelve {clave: (valor, nº de línea)}.
    El orden del dict es el del archivo (la primera clave debe ser la cabecera)."""
    fields: dict[str, tuple[str, int]] = {}
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError as e:
        raise LoadError(f"no se pudo leer el archivo ({e.strerror})", path)

    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):          # línea vacía o comentario
            continue

        parts = line.split(None, 1)                   # separa clave y resto
        key = parts[0]
        rest = parts[1] if len(parts) > 1 else ""

        if key not in allowed:
            raise LoadError(f"clave desconocida '{key}'", path, number)
        if key in fields:
            raise LoadError(f"clave duplicada '{key}'", path, number)

        value = rest.split("#", 1)[0].strip()         # quita comentario al final de la línea
        if not value:
            raise LoadError(f"falta el valor de '{key}'", path, number)

        fields[key] = (value, number)
    return fields


def check_header(fields, header: str, path: Path) -> None:
    """La primera clave del archivo debe ser 'terrain' u 'object'."""
    if not fields:
        raise LoadError("archivo vacío", path)
    first = next(iter(fields))
    if first != header:
        raise LoadError(f"la primera línea debe ser '{header} Nombre'",
                        path, fields[first][1])


def require_all(fields, keys, path: Path) -> None:
    """Comprueba que estén todas las claves obligatorias."""
    for key in keys:
        if key not in fields:
            raise LoadError(f"falta la clave obligatoria '{key}'", path)


def get_name(fields, key: str, path: Path) -> str:
    value, line = fields[key]
    if len(value.split()) != 1:
        raise LoadError(f"el nombre '{value}' debe ser una sola palabra", path, line)
    return value


def get_char(fields, path: Path) -> str:
    value, line = fields["char"]
    if len(value) != 1:
        raise LoadError(f"'char' debe ser un solo carácter, no '{value}'", path, line)
    if value == "#":
        raise LoadError("'#' no se puede usar como char (inicia comentarios)", path, line)
    return value


def get_int(fields, key: str, path: Path, minimum: int) -> int:
    value, line = fields[key]
    try:
        number = int(value)
    except ValueError:
        raise LoadError(f"'{key}' debe ser un entero, no '{value}'", path, line)
    if number < minimum:
        raise LoadError(f"'{key}' debe ser >= {minimum}", path, line)
    return number

def get_bool(fields, key: str, path: Path) -> bool:
    value, line = fields[key]
    if value == "true":
        return True
    if value == "false":
        return False
    raise LoadError(f"'{key}' debe ser true o false, no '{value}'", path, line)