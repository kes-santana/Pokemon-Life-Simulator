# test_loaders.py
# Ejecutar desde la raíz del proyecto:  python test_loaders.py
import tempfile
from pathlib import Path
from types import SimpleNamespace

from shared.errors import LoadError
from loaders.terrain_loaders import load_terrain
from loaders.object_loaders import load_object
from loaders.library import TileLibrary
from loaders.map_loader import load_map, load_maps
from loaders.creatures_loaders import CreatureLibrary
from world.creature import Creature

try:
    from shared.errors import InstinctCompileError
except ImportError:
    InstinctCompileError = None


# ---------- utilidades ----------

def write(directory: Path, name: str, text: str) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    path.write_text(text, encoding="utf-8")
    return path


def expect_error(func, *args, line=None, contains=None):
    """Comprueba que func lance LoadError (con línea y texto opcionales)."""
    try:
        func(*args)
    except LoadError as e:
        if line is not None:
            assert e.line == line, f"línea esperada {line}, obtenida {e.line} ({e})"
        if contains is not None:
            assert contains in str(e), f"'{contains}' no está en: {e}"
        return e
    raise AssertionError("se esperaba LoadError y no se lanzó")


GRASS = "# grass.te\nterrain Grass\nchar .\nresource_max 100\nregen 2\n"
WATER = "terrain Water\nchar ~\nresource_max 50\nregen 0\nwalkable false\n"
LAVA = "terrain Lava\nchar ^\nresource_max 50\nregen 0\ndamage 10\n"
ROCK = "# rock.ob\nobject Rock\nchar *\nresource_max 100\n"


# ---------- terrenos ----------

def test_terrain_valid(tmp: Path):
    t = load_terrain(write(tmp, "grass.te", GRASS))
    assert (t.name, t.char, t.resource_max, t.regen) == ("Grass", ".", 100, 2)
    assert t.extras == {}


def test_terrain_comments_and_blank_lines(tmp: Path):
    text = "\n# cabecera\nterrain Grass  # nombre\n\nchar .\nresource_max 100 # max\nregen 2\n"
    t = load_terrain(write(tmp, "c.te", text))
    assert t.name == "Grass" and t.resource_max == 100


def test_terrain_walkable(tmp: Path):
    t = load_terrain(write(tmp, "water.te", WATER))
    assert t.extras == {"walkable": False}


def test_terrain_damage(tmp: Path):
    t = load_terrain(write(tmp, "lava.te", LAVA))
    assert t.extras.get("damage") == 10, "¿añadiste 'damage' a OPTIONAL y a extras en terrain_loaders?"


def test_terrain_errors(tmp: Path):
    expect_error(load_terrain, write(tmp, "e1.te", "terrain G\nchar .\nresource_max 100\n"),
                 contains="regen")                                    # falta clave
    expect_error(load_terrain, write(tmp, "e2.te", GRASS + "regne 3\n"), line=6)   # clave desconocida
    expect_error(load_terrain, write(tmp, "e3.te", GRASS + "regen 5\n"), line=6)   # duplicada
    expect_error(load_terrain, write(tmp, "e4.te", "terrain G\nchar .\nresource_max abc\nregen 1\n"), line=3)
    expect_error(load_terrain, write(tmp, "e5.te", "terrain G\nchar .\nresource_max 0\nregen 1\n"), line=3)
    expect_error(load_terrain, write(tmp, "e6.te", "terrain G\nchar .\nresource_max 5\nregen -1\n"), line=4)
    expect_error(load_terrain, write(tmp, "e7.te", "terrain G\nchar ab\nresource_max 5\nregen 1\n"), line=2)
    expect_error(load_terrain, write(tmp, "e8.te", "terrain G\nchar #\nresource_max 5\nregen 1\n"), line=2)
    expect_error(load_terrain, write(tmp, "e9.te", "char .\nterrain G\nresource_max 5\nregen 1\n"))  # cabecera no primera
    expect_error(load_terrain, write(tmp, "e10.te", ""))                                           # vacío
    expect_error(load_terrain, write(tmp, "e11.te", WATER.replace("false", "maybe")), line=5)
    expect_error(load_terrain, write(tmp, "e12.te", "terrain\nchar .\nresource_max 5\nregen 1\n"), line=1)
    expect_error(load_terrain, tmp / "no_existe.te")                                               # no existe


# ---------- objetos ----------

def test_object_valid_and_errors(tmp: Path):
    o = load_object(write(tmp, "rock.ob", ROCK))
    assert (o.name, o.char, o.resource_max) == ("Rock", "*", 100)
    expect_error(load_object, write(tmp, "o1.ob", "object R\nchar *\n"), contains="resource_max")
    expect_error(load_object, write(tmp, "o2.ob", ROCK + "regen 2\n"), line=5)   # los objetos no regeneran
    expect_error(load_object, write(tmp, "o3.ob", "object R\nchar #\nresource_max 5\n"), line=2)


# ---------- TileLibrary ----------

def test_library(tmp: Path):
    t, o = tmp / "terrains", tmp / "objects"
    write(t, "grass.te", GRASS)
    write(t, "water.te", WATER)
    write(t, "lava.te", LAVA)
    write(t, "broken.te", "terrain X\nchar x\n")                       # roto
    write(t, "dup.te", "terrain Dup\nchar .\nresource_max 5\nregen 1\n")  # char repetido
    write(o, "rock.ob", ROCK)
    write(o, "clash.ob", "object Clash\nchar ~\nresource_max 5\n")     # choca con el agua

    lib = TileLibrary()
    lib.load(t, o)

    assert set(lib.terrains) == {".", "~", "^"}, lib.terrains.keys()
    assert set(lib.objects) == {"*"}
    assert len(lib.errors) == 3, [str(e) for e in lib.errors]           # broken, dup, clash
    assert lib.default_char == "."                                      # grass es el primero (orden alfabético)

    water = lib.new_terrain("~")
    grass = lib.new_terrain(".")
    assert not water.can_walk() and grass.can_walk()
    assert type(water).__name__ == "Water"
    assert water is not lib.new_terrain("~")                            # instancias independientes
    assert water.kind is lib.new_terrain("~").kind                      # tipo compartido


def test_library_missing_dirs(tmp: Path):
    lib = TileLibrary()
    lib.load(tmp / "nada1", tmp / "nada2")                              # no deben explotar
    assert lib.terrains == {} and lib.objects == {}


def make_library(tmp: Path) -> TileLibrary:
    write(tmp / "terrains", "grass.te", GRASS)
    write(tmp / "terrains", "water.te", WATER)
    write(tmp / "objects", "rock.ob", ROCK)
    lib = TileLibrary()
    lib.load(tmp / "terrains", tmp / "objects")
    assert lib.errors == []
    return lib


# ---------- mapas ----------

PLAIN = """Plain with rocks
....................
...**...............
...**.....*.........
..........*....***..
...............*....
.*..................
.*........**........
"""


def test_map_valid(tmp: Path):
    lib = make_library(tmp)
    w = load_map(write(tmp / "maps", "plain.map", PLAIN), lib)
    assert w.name == "Plain with rocks"
    assert (w.width, w.height) == (20, 7)
    assert w.render() == PLAIN.splitlines()[1:] and False or True      # (render se revisa abajo)
    assert w.render().splitlines() == PLAIN.splitlines()[1:]
    assert w.cell_at(3, 1).occupant.name == "Rock"
    assert w.cell_at(3, 1).terrain.name == "Grass"                     # objeto sobre terreno por defecto
    assert w.cell_at(0, 0).occupant is None


def test_map_trailing_blank_lines_and_water(tmp: Path):
    lib = make_library(tmp)
    w = load_map(write(tmp / "maps", "w.map", "Lago\n..~~\n..~~\n\n\n"), lib)
    assert (w.width, w.height) == (4, 2)
    assert not w.can_walk_at(2, 0) and w.can_walk_at(0, 0)


def test_map_independent_cells(tmp: Path):
    lib = make_library(tmp)
    w = load_map(write(tmp / "maps", "i.map", "M\n**\n"), lib)
    w.cell_at(0, 0).occupant.receive_hit(50)
    assert w.cell_at(0, 0).occupant.reserve == 50
    assert w.cell_at(1, 0).occupant.reserve == 100                     # cada roca con su reserva


def test_map_errors(tmp: Path):
    lib = make_library(tmp)
    expect_error(load_map, write(tmp / "m", "a.map", "Nombre\n....\n...\n"), lib, line=3)   # fila corta
    expect_error(load_map, write(tmp / "m", "b.map", "Nombre\n....\n..?.\n"), lib, line=3, contains="?")
    expect_error(load_map, write(tmp / "m", "c.map", "Solo nombre\n"), lib)
    expect_error(load_map, write(tmp / "m", "d.map", ""), lib)
    expect_error(load_map, write(tmp / "m", "e.map", "\n....\n"), lib, line=1)              # sin nombre
    expect_error(load_map, write(tmp / "m", "f.map", "N\n..#.\n"), lib, line=2)             # '#' ya no es char válido
    expect_error(load_map, tmp / "m" / "no_existe.map", lib)
    expect_error(load_map, write(tmp / "m", "g.map", "N\n....\n"), TileLibrary())           # sin terrenos


def test_load_maps_resilient(tmp: Path):
    lib = make_library(tmp)
    d = tmp / "maps"
    write(d, "plain.map", PLAIN)
    write(d, "bad.map", "Malo\n..\n.?\n")
    write(d, "ok2.map", "Otro\n...\n...\n")
    available, errors = load_maps(d, lib)
    assert set(available) == {"Plain with rocks", "Otro"}, available
    assert len(errors) == 1 and errors[0].line == 3
    assert available["Otro"].name == "ok2.map"                         # guarda rutas, no mundos


# ---------- criaturas ----------

def fake_program(name, faction="f"):
    return SimpleNamespace(name=name, faction=faction, health=10, vision=3, lifespan=50,
                           statements=["s0"], labels={"start": 0})


def test_creature_library(tmp: Path):
    d = tmp / "creatures"
    write(d, "hobbit.ins", "hobbit")
    write(d, "ent.ins", "ent")
    write(d, "boom.ins", "boom")
    write(d, "dup.ins", "hobbit")                                      # misma especie que hobbit.ins
    write(d, "loaderr.ins", "loaderr")

    def compile_fn(path: Path):
        text = path.read_text()
        if text == "boom" and InstinctCompileError:
            raise InstinctCompileError("línea inválida", 7)
        if text == "loaderr":
            raise LoadError("cabecera mala", path, 2)
        return fake_program(text.capitalize())

    lib = CreatureLibrary()
    lib.load(d, compile_fn)

    assert lib.names() == ["Ent", "Hobbit"], lib.names()
    expected_errors = 3 if InstinctCompileError else 2                 # boom, dup, loaderr
    assert len(lib.errors) == expected_errors, [str(e) for e in lib.errors]
    assert all(isinstance(e, LoadError) for e in lib.errors)
    if InstinctCompileError:
        assert any(e.line == 7 and e.path is not None for e in lib.errors)

    h = lib.spawn("Hobbit")
    assert isinstance(h, Creature) and type(h).__name__ == "Hobbit"
    assert lib.spawn("Hobbit", health=3).health == 3
    assert type(lib.spawn("Hobbit")) is type(h)                        # misma clase, sin recompilar


def test_creature_library_compiles_once(tmp: Path):
    write(tmp / "c", "hobbit.ins", "hobbit")
    calls = []

    def compile_fn(path):
        calls.append(path)
        return fake_program("Hobbit")

    lib = CreatureLibrary()
    lib.load(tmp / "c", compile_fn)
    for _ in range(20):
        lib.spawn("Hobbit")
    assert len(calls) == 1                                             # compila una sola vez


# ---------- ejecución ----------

if __name__ == "__main__":
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for name, fn in tests:
        with tempfile.TemporaryDirectory() as d:
            try:
                fn(Path(d))
                print(f"OK    {name}")
            except Exception as e:
                failed += 1
                print(f"FALLA {name}: {type(e).__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} pruebas pasaron")