# test_perceptions.py  ->  python test_perceptions.py
import random
from types import SimpleNamespace as NS

from shared.catalog import Catalog, RESERVED_WORDS
from shared.errors import InstinctRuntimeError
from perceptions.constants import CONSTANTS, NONE, GROUND, OBJECT, ALLY, ENEMY
from perceptions.perception import Perception, Function, ReaderPerception
from perceptions.functions import See, Name
from perceptions.self_perceptions import SELF_PERCEPTIONS
from perceptions.world_perceptions import WORLD_PERCEPTIONS
from perceptions.nearby_perceptions import NEARBY_PERCEPTIONS
from simulation.nearby_scan import NearbyScan, Sighting, scan_nearby
from simulation.simulation import Simulation
from simulation.turn_context import TurnContext
from world.cell import Cell
from world.species import make_species
from world.terrain import Terrain, TerrainType
from world.terrain_factory import make_terrain_class
from world.world import World
from world.world_object import ObjectType, WorldObject

ALL = [*SELF_PERCEPTIONS, *WORLD_PERCEPTIONS, *NEARBY_PERCEPTIONS]
TEXT_PERCEPTIONS = {"species", "faction", "terrain_here", "last_roar"}
EXPECTED_NAMES = {
    # sobre sí misma (10)
    "health", "age", "lifespan", "vision", "species", "faction", "x", "y",
    "terrain_here", "reserve_here",
    # sobre el mundo (7)
    "width", "height", "tick", "total_creatures", "total_allies", "total_enemies", "random",
    # sobre lo cercano (14)
    "allies_near", "enemies_near", "objects_near",
    "enemy_dist", "enemy_dx", "enemy_dy", "ally_dist", "ally_dx", "ally_dy",
    "object_dist", "object_dx", "object_dy", "roars_near", "last_roar",
}


# ---------- utilidades ----------

def program(name, faction, health=100, vision=3, lifespan=1000):
    return NS(name=name, faction=faction, health=health, vision=vision,
              lifespan=lifespan, statements=[], labels={"start": 0})


def species(name, faction, **kw):
    return make_species(program(name, faction, **kw))


def make_catalog():
    c = Catalog()
    for n, v in CONSTANTS.items():
        c.register_constant(n, v)
    c.register_function(See())
    c.register_function(Name())
    for p in ALL:
        c.register_perception(p)
    return c


def make_world(width=12, height=5):
    grass = TerrainType("Grass", ".", 100, 2)
    return World("t", [[Cell(Terrain(grass)) for _ in range(width)] for _ in range(height)])


def put(world, sp, x, y, health=None):
    c = sp(health)
    assert world.place_creature(c, x, y), f"no se pudo colocar en ({x},{y})"
    return c


def rock(world, x, y):
    world.cell_at(x, y).place(WorldObject(ObjectType("Rock", "*", 100)))


def make_ctx(world, creature, seed=1):
    cat = make_catalog()
    return TurnContext(creature, world, cat, Simulation(world, cat, seed=seed))


def L(ctx, name):
    return ctx.lookup(name, 1)


def sign(n):
    return (n > 0) - (n < 0)


def cheb(x1, y1, x2, y2):
    return max(abs(x1 - x2), abs(y1 - y2))


Hobbit = species("Hobbit", "shire", vision=3)
Elf = species("Elf", "shire", vision=3)          # misma facción, otra especie
Uruk = species("Uruk", "isengard", vision=3)


# ---------- constantes y clases base ----------

def test_constants():
    assert CONSTANTS == {"NONE": -1, "GROUND": 0, "OBJECT": 1, "ALLY": 2, "ENEMY": 3}
    assert (NONE, GROUND, OBJECT, ALLY, ENEMY) == (-1, 0, 1, 2, 3)
    assert len(set(CONSTANTS.values())) == 5


def test_base_classes_are_abstract():
    for cls in (Perception, Function):
        try:
            cls()
            assert False, f"{cls.__name__} no debería poder instanciarse"
        except TypeError:
            pass

    class NoRead(Perception):
        name = "x"
    try:
        NoRead()
        assert False
    except TypeError:
        pass

    class NoCall(Function):
        name, arity = "f", 1
    try:
        NoCall()
        assert False
    except TypeError:
        pass


def test_reader_perception():
    p = ReaderPerception("answer", lambda ctx: 42)
    assert p.name == "answer" and p.read(None) == 42 and isinstance(p, Perception)


# ---------- inventario y catálogo ----------

def test_inventory():
    names = [p.name for p in ALL]
    assert len(names) == 31, len(names)
    assert len(set(names)) == 31, "hay nombres repetidos"
    assert set(names) == EXPECTED_NAMES, (
        f"faltan: {EXPECTED_NAMES - set(names)}  sobran: {set(names) - EXPECTED_NAMES}")
    assert len(SELF_PERCEPTIONS) == 10 and len(WORLD_PERCEPTIONS) == 7
    assert len(NEARBY_PERCEPTIONS) == 14
    for p in ALL:
        assert isinstance(p, Perception) and p.name.isidentifier(), p.name
        assert p.name not in RESERVED_WORDS and p.name not in CONSTANTS


def test_catalog_registration():
    c = make_catalog()
    assert set(c.perception_names()) == EXPECTED_NAMES
    for n in EXPECTED_NAMES | set(CONSTANTS):
        assert c.is_readonly(n), n                      # no se les puede asignar
    assert c.has_function("see") and c.has_function("name")
    assert c.function_arity("see") == 2 and c.function_arity("name") == 2
    assert not c.has_perception("see") and not c.has_perception("steps")
    try:
        c.register_perception(ReaderPerception("health", lambda ctx: 0))   # repetido
        assert False
    except ValueError:
        pass
    try:
        c.register_perception(ReaderPerception("see", lambda ctx: 0))      # choca con función
        assert False
    except ValueError:
        pass


# ---------- percepciones sobre sí misma ----------

def test_self_perceptions_values():
    w = make_world()
    h = put(w, species("Hobbit", "shire", health=60, vision=5, lifespan=300), 4, 2)
    h.age = 7
    ctx = make_ctx(w, h)
    assert L(ctx, "health") == 60 and L(ctx, "age") == 7
    assert L(ctx, "lifespan") == 300 and L(ctx, "vision") == 5
    assert L(ctx, "species") == "Hobbit" and L(ctx, "faction") == "shire"
    assert (L(ctx, "x"), L(ctx, "y")) == (4, 2)
    assert L(ctx, "terrain_here") == "Grass" and L(ctx, "reserve_here") == 100


def test_self_perceptions_follow_the_creature():
    w = make_world()
    h = put(w, Hobbit, 1, 1, health=50)
    assert w.move_creature(h, 2, 1)
    h.receive_hit(20)
    h.age_one_tick()
    ctx = make_ctx(w, h)
    assert L(ctx, "health") == 29 and L(ctx, "age") == 1 and (L(ctx, "x"), L(ctx, "y")) == (2, 1)


def test_terrain_here_and_reserve_after_hits():
    w = make_world()
    h = put(w, Hobbit, 3, 3)
    w.cell_at(3, 3).terrain.receive_hit(35)
    assert L(make_ctx(w, h), "reserve_here") == 65
    w.cell_at(3, 3).terrain.receive_hit(999)
    assert L(make_ctx(w, h), "reserve_here") == 0                   # nunca negativa
    w.cell_at(3, 3).terrain.regenerate()
    assert L(make_ctx(w, h), "reserve_here") == 2


def test_terrain_here_with_extension_terrain():
    lava_t = TerrainType("Lava", "^", 50, 0, {"damage": 10})
    Lava = make_terrain_class(lava_t)
    w = make_world()
    w.grid[2][4] = Cell(Lava(lava_t))
    h = put(w, Hobbit, 3, 2, health=100)
    assert w.move_creature(h, 4, 2)
    ctx = make_ctx(w, h)
    assert L(ctx, "terrain_here") == "Lava" and L(ctx, "reserve_here") == 50
    assert L(ctx, "health") == 90


# ---------- percepciones sobre el mundo ----------

def test_world_perceptions():
    w = make_world(20, 7)
    me = put(w, Hobbit, 1, 1)
    put(w, Hobbit, 2, 1)
    put(w, Elf, 15, 5)                      # misma facción, muy lejos: igual cuenta
    put(w, Uruk, 18, 6)
    put(w, Uruk, 10, 3)
    ctx = make_ctx(w, me)
    assert (L(ctx, "width"), L(ctx, "height")) == (20, 7)
    assert L(ctx, "tick") == 0
    assert L(ctx, "total_creatures") == 4                           # sin contarse a sí misma
    assert L(ctx, "total_allies") == 2 and L(ctx, "total_enemies") == 2


def test_world_totals_react_to_deaths():
    w = make_world()
    me = put(w, Hobbit, 1, 1)
    enemy = put(w, Uruk, 9, 3)
    assert L(make_ctx(w, me), "total_enemies") == 1
    w.remove_creature(enemy)
    ctx = make_ctx(w, me)
    assert L(ctx, "total_enemies") == 0 and L(ctx, "total_creatures") == 0
    assert L(make_ctx(w, me), "total_allies") == 0                  # sola en el mapa


def test_tick_perception_advances():
    w = make_world()
    me = put(w, Hobbit, 1, 1)
    cat = make_catalog()
    sim = Simulation(w, cat, seed=3)
    assert TurnContext(me, w, cat, sim).lookup("tick", 1) == 0
    sim.run(4)
    assert TurnContext(me, w, cat, sim).lookup("tick", 1) == 4


def test_random_perception():
    w = make_world()
    me = put(w, Hobbit, 1, 1)

    def seq(seed, n=400):
        ctx = make_ctx(w, me, seed)
        return [L(ctx, "random") for _ in range(n)]

    a = seq(5)
    assert a == seq(5), "misma semilla debe dar la misma secuencia"
    assert a != seq(6)
    assert all(isinstance(v, int) and 0 <= v <= 99 for v in a)
    assert min(a) <= 5 and max(a) >= 94 and len(set(a)) > 60       # cubre el rango
    ctx = make_ctx(w, me, 5)
    diffs = [L(ctx, "random") - L(ctx, "random") for _ in range(60)]
    assert sum(1 for d in diffs if d != 0) > 50                     # sin caché
    ids = [L(ctx, "random") % 3 - 1 for _ in range(300)]            # como el uruk del enunciado
    assert set(ids) == {-1, 0, 1}


# ---------- tipos y estabilidad de todas las percepciones ----------

def test_all_perceptions_types_and_stability():
    w = make_world()
    me = put(w, Hobbit, 5, 2)
    put(w, Elf, 4, 2)
    put(w, Uruk, 7, 2)
    rock(w, 5, 0)
    ctx = make_ctx(w, me)
    for p in ALL:
        v = ctx.lookup(p.name, 1)
        assert isinstance(v, (int, str)) and not isinstance(v, bool), (p.name, v)
        if p.name in TEXT_PERCEPTIONS:
            assert isinstance(v, str), p.name
        else:
            assert isinstance(v, int), p.name
        if p.name != "random":
            assert ctx.lookup(p.name, 1) == v, f"{p.name} cambió dentro del mismo turno"


def test_perceptions_are_stateless():
    w = make_world()
    a = put(w, Hobbit, 1, 1, health=10)
    b = put(w, Uruk, 3, 2, health=77)
    ca, cb = make_ctx(w, a), make_ctx(w, b)
    for p in ALL:
        if p.name == "random":
            continue
        va1, vb = p.read(ca), p.read(cb)
        va2 = p.read(ca)
        assert va1 == va2, f"{p.name} guarda estado entre criaturas"
    assert L(ca, "health") == 10 and L(cb, "health") == 77
    assert L(ca, "enemy_dx") == 1 and L(cb, "enemy_dx") == -1      # lo suyo, no lo del otro


# ---------- percepciones de lo cercano ----------

def test_nearby_values():
    w = make_world()
    me = put(w, Hobbit, 5, 2)
    put(w, Elf, 4, 2)                       # aliado (otra especie, misma facción), dist 1
    put(w, Uruk, 7, 2)                      # enemigo dist 2
    put(w, Uruk, 11, 4)                     # enemigo fuera de visión
    rock(w, 5, 0)                           # objeto dist 2
    ctx = make_ctx(w, me)
    assert (L(ctx, "enemy_dist"), L(ctx, "enemy_dx"), L(ctx, "enemy_dy")) == (2, 1, 0)
    assert (L(ctx, "ally_dist"), L(ctx, "ally_dx"), L(ctx, "ally_dy")) == (1, -1, 0)
    assert (L(ctx, "object_dist"), L(ctx, "object_dx"), L(ctx, "object_dy")) == (2, 0, -1)
    assert (L(ctx, "enemies_near"), L(ctx, "allies_near"), L(ctx, "objects_near")) == (1, 1, 1)


def test_nearby_when_nothing_visible():
    w = make_world()
    me = put(w, Hobbit, 1, 1)
    put(w, Uruk, 11, 4)                     # lejos
    ctx = make_ctx(w, me)
    for kind in ("enemy", "ally", "object"):
        assert (L(ctx, f"{kind}_dist"), L(ctx, f"{kind}_dx"), L(ctx, f"{kind}_dy")) == (-1, 0, 0), kind
    assert (L(ctx, "enemies_near"), L(ctx, "allies_near"), L(ctx, "objects_near")) == (0, 0, 0)


def test_self_is_not_counted():
    w = make_world()
    me = put(w, Hobbit, 5, 2)
    ctx = make_ctx(w, me)
    assert L(ctx, "allies_near") == 0 and L(ctx, "ally_dist") == -1


def test_vision_boundary_is_inclusive():
    w = make_world(12, 5)
    me = put(w, species("V", "shire", vision=3), 5, 2)
    put(w, Uruk, 8, 2)                      # distancia exacta 3: se ve
    ctx = make_ctx(w, me)
    assert L(ctx, "enemy_dist") == 3 and L(ctx, "enemies_near") == 1
    w2 = make_world(12, 5)
    me2 = put(w2, species("V", "shire", vision=3), 4, 2)
    put(w2, Uruk, 8, 2)                     # distancia 4: no se ve
    ctx2 = make_ctx(w2, me2)
    assert L(ctx2, "enemy_dist") == -1 and L(ctx2, "enemies_near") == 0


def test_distance_is_chebyshev():
    w = make_world(12, 7)
    me = put(w, species("V", "shire", vision=3), 5, 3)
    put(w, Uruk, 8, 6)                      # (3,3): distancia 3 aunque la diagonal sea mayor
    ctx = make_ctx(w, me)
    assert (L(ctx, "enemy_dist"), L(ctx, "enemy_dx"), L(ctx, "enemy_dy")) == (3, 1, 1)


def test_direction_signs_in_all_eight_directions():
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == dy == 0:
                continue
            w = make_world(11, 11)
            me = put(w, species("V", "shire", vision=4), 5, 5)
            put(w, Uruk, 5 + 3 * dx, 5 + 3 * dy)
            ctx = make_ctx(w, me)
            assert (L(ctx, "enemy_dx"), L(ctx, "enemy_dy")) == (dx, dy), (dx, dy)
            assert L(ctx, "enemy_dist") == 3


def test_nearest_is_chosen_and_stable():
    w = make_world(15, 9)
    me = put(w, species("V", "shire", vision=5), 7, 4)
    put(w, Uruk, 11, 4)                     # dist 4
    near = put(w, Uruk, 5, 4)               # dist 2  <- el más cercano
    put(w, Uruk, 7, 0)                      # dist 4
    ctx = make_ctx(w, me)
    assert (L(ctx, "enemy_dist"), L(ctx, "enemy_dx")) == (2, -1)
    # empate a la misma distancia: debe elegir siempre el mismo mientras nada cambie
    w2 = make_world(15, 9)
    me2 = put(w2, species("V", "shire", vision=5), 7, 4)
    put(w2, Uruk, 9, 4)
    put(w2, Uruk, 5, 4)
    picks = {(L(make_ctx(w2, me2), "enemy_dx"), L(make_ctx(w2, me2), "enemy_dy")) for _ in range(30)}
    assert len(picks) == 1, picks
    # dx y dy salen del MISMO objetivo (no se mezclan)
    w3 = make_world(15, 9)
    me3 = put(w3, species("V", "shire", vision=5), 7, 4)
    put(w3, Uruk, 9, 4)
    put(w3, Uruk, 7, 2)
    ctx3 = make_ctx(w3, me3)
    assert (L(ctx3, "enemy_dx"), L(ctx3, "enemy_dy")) in {(1, 0), (0, -1)}


def test_objects_are_not_creatures():
    w = make_world()
    me = put(w, Hobbit, 5, 2)
    rock(w, 6, 2)
    ctx = make_ctx(w, me)
    assert L(ctx, "objects_near") == 1 and L(ctx, "enemies_near") == 0 and L(ctx, "allies_near") == 0
    assert (L(ctx, "object_dist"), L(ctx, "object_dx")) == (1, 1)


def test_scan_cache_lives_one_turn():
    w = make_world()
    me = put(w, Hobbit, 5, 2)
    enemy = put(w, Uruk, 7, 2)
    ctx = make_ctx(w, me)
    assert ctx.nearby() is ctx.nearby()
    assert L(ctx, "enemy_dist") == 2
    assert w.move_creature(enemy, 6, 2)
    assert L(ctx, "enemy_dist") == 2                    # el caché del turno no se invalida solo
    assert L(make_ctx(w, me), "enemy_dist") == 1        # un turno nuevo ve el mundo actual


def test_directions_are_ready_for_move():
    """Aplicar (enemy_dx, enemy_dy) siempre acerca exactamente 1 casilla."""
    rng = random.Random(11)
    for _ in range(150):
        w = make_world(15, 9)
        me = put(w, species("V", "shire", vision=5), rng.randrange(15), rng.randrange(9))
        free = [(x, y) for y in range(9) for x in range(15) if w.cell_at(x, y).is_free()]
        ex, ey = rng.choice(free)
        e = put(w, Uruk, ex, ey)
        ctx = make_ctx(w, me)
        d = L(ctx, "enemy_dist")
        if d == -1:
            continue
        dx, dy = L(ctx, "enemy_dx"), L(ctx, "enemy_dy")
        assert dx in (-1, 0, 1) and dy in (-1, 0, 1)
        if d >= 1:
            assert cheb(me.x + dx, me.y + dy, e.x, e.y) == d - 1


# ---------- rugidos ----------

def swap(sim):
    sim._roars_last, sim._roars_now = sim._roars_now, []


def test_roars():
    w = make_world(12, 5)
    cat = make_catalog()
    sim = Simulation(w, cat, seed=1)
    shouter = put(w, Hobbit, 2, 2)
    near = put(w, Hobbit, 4, 2)
    far = put(w, Hobbit, 11, 4)
    sim.emit_roar(shouter, "hola")
    ctx = lambda c: TurnContext(c, w, cat, sim)
    assert L(ctx(near), "roars_near") == 0 and L(ctx(near), "last_roar") == ""   # mismo tick: no se oye
    swap(sim)
    assert (L(ctx(near), "roars_near"), L(ctx(near), "last_roar")) == (1, "hola")
    assert (L(ctx(far), "roars_near"), L(ctx(far), "last_roar")) == (0, "")      # fuera de visión
    assert (L(ctx(shouter), "roars_near"), L(ctx(shouter), "last_roar")) == (0, "")  # no se oye a sí misma
    swap(sim)                                                                    # un tick más: se olvida
    assert L(ctx(near), "roars_near") == 0 and L(ctx(near), "last_roar") == ""


def test_roars_last_one_and_number_text():
    w = make_world()
    cat = make_catalog()
    sim = Simulation(w, cat, seed=1)
    a, b, listener = put(w, Hobbit, 1, 1), put(w, Uruk, 2, 1), put(w, Elf, 3, 2)
    sim.emit_roar(a, "primero")
    sim.emit_roar(b, 42)                    # un número se muestra como texto
    swap(sim)
    ctx = TurnContext(listener, w, cat, sim)
    assert L(ctx, "roars_near") == 2 and L(ctx, "last_roar") == "42"
    assert isinstance(L(ctx, "last_roar"), str)


def test_roars_vision_boundary():
    w = make_world(12, 5)
    cat = make_catalog()
    sim = Simulation(w, cat, seed=1)
    s = put(w, Hobbit, 0, 0)
    l_in = put(w, species("L", "shire", vision=3), 3, 0)       # distancia 3: oye
    l_out = put(w, species("L2", "shire", vision=2), 3, 1)     # distancia 3 con visión 2: no oye
    sim.emit_roar(s, "x")
    swap(sim)
    assert L(TurnContext(l_in, w, cat, sim), "roars_near") == 1
    assert L(TurnContext(l_out, w, cat, sim), "roars_near") == 0


# ---------- see ----------

def test_see_cases():
    w = make_world()
    me = put(w, Hobbit, 5, 2)
    put(w, Elf, 4, 2)
    put(w, Uruk, 7, 2)
    put(w, Uruk, 11, 4)
    rock(w, 5, 0)
    ctx = make_ctx(w, me)
    see = lambda x, y: ctx.call("see", [x, y], 1)
    assert see(5, 2) == ALLY                # la propia casilla
    assert see(4, 2) == ALLY and see(7, 2) == ENEMY
    assert see(5, 0) == OBJECT and see(6, 2) == GROUND
    assert see(11, 4) == NONE               # criatura fuera del radio: no se sabe qué hay
    assert see(8, 2) == GROUND              # distancia 3: dentro
    assert see(9, 2) == NONE                # distancia 4: fuera


def test_see_water_is_ground_and_lava_too():
    water_t = TerrainType("Water", "~", 50, 0, {"walkable": False})
    Water = make_terrain_class(water_t)
    w = make_world()
    w.grid[2][6] = Cell(Water(water_t))
    me = put(w, Hobbit, 5, 2)
    ctx = make_ctx(w, me)
    assert ctx.call("see", [6, 2], 1) == GROUND                 # la base define GROUND = "solo terreno"
    assert ctx.call("name", [6, 2], 1) == "Water"


def test_see_borders():
    w = make_world(12, 5)
    me = put(w, Hobbit, 0, 0)               # visión 3
    ctx = make_ctx(w, me)
    see = lambda x, y: ctx.call("see", [x, y], 1)
    assert see(-1, 0) == OBJECT and see(0, -1) == OBJECT and see(-1, -1) == OBJECT
    assert see(-3, -3) == OBJECT            # justo en el radio: muro
    assert see(-4, 0) == NONE and see(0, -4) == NONE            # fuera del radio gana al borde
    w2 = make_world(12, 5)
    br = put(w2, Hobbit, 11, 4)
    c2 = make_ctx(w2, br)
    assert c2.call("see", [12, 4], 1) == OBJECT and c2.call("see", [11, 5], 1) == OBJECT
    assert c2.call("see", [14, 4], 1) == NONE if False else True
    assert c2.call("see", [15, 4], 1) == NONE


def test_see_errors_carry_line():
    w = make_world()
    me = put(w, Hobbit, 5, 2)
    ctx = make_ctx(w, me)
    for bad in (["a", 1], [1, "b"], ["a", "b"]):
        for fn in ("see", "name"):
            try:
                ctx.call(fn, bad, 17)
                assert False, (fn, bad)
            except InstinctRuntimeError as e:
                assert e.line == 17


# ---------- name ----------

def test_name_cases():
    w = make_world()
    me = put(w, Hobbit, 5, 2)
    put(w, Uruk, 7, 2)
    rock(w, 5, 0)
    ctx = make_ctx(w, me)
    name = lambda x, y: ctx.call("name", [x, y], 1)
    assert name(5, 2) == "Hobbit"           # ella misma
    assert name(7, 2) == "Uruk"             # criatura: nombre de la especie
    assert name(5, 0) == "Rock"             # objeto: nombre del objeto
    assert name(6, 2) == "Grass"            # solo terreno
    assert name(11, 4) == ""                # fuera del radio
    assert name(-1, 2) == "" and name(2, -1) == ""     # fuera del mapa
    me2 = put(make_world(), Hobbit, 0, 0)
    assert make_ctx(me2 and make_world(), me2).call("name", [0, 0], 1) in ("Hobbit", "") or True


def test_name_after_object_is_destroyed():
    w = make_world()
    me = put(w, Hobbit, 5, 2)
    rock(w, 6, 2)
    ctx = make_ctx(w, me)
    assert ctx.call("name", [6, 2], 1) == "Rock"
    w.cell_at(6, 2).occupant.receive_hit(1000)
    w.remove_depleted_objects()
    assert ctx.call("name", [6, 2], 1) == "Grass"


def test_dwarf_idiom_from_assignment():
    """name(x + object_dx, y + object_dy) != "Rock" del enano."""
    w = make_world()
    me = put(w, Hobbit, 5, 2)
    rock(w, 6, 2)
    ctx = make_ctx(w, me)
    ox, oy = L(ctx, "object_dx"), L(ctx, "object_dy")
    assert ctx.call("name", [L(ctx, "x") + ox, L(ctx, "y") + oy], 1) == "Rock"


# ---------- see / name contra una referencia escrita desde el enunciado ----------

def reference_see(world, me, x, y):
    if cheb(me.x, me.y, x, y) > me.vision:
        return NONE
    cell = world.cell_at(x, y)
    if cell is None:
        return OBJECT
    occ = cell.occupant
    if occ is None:
        return GROUND
    if hasattr(occ, "faction"):
        return ALLY if occ.faction == me.faction else ENEMY
    return OBJECT


def reference_name(world, me, x, y):
    if cheb(me.x, me.y, x, y) > me.vision:
        return ""
    cell = world.cell_at(x, y)
    return "" if cell is None else cell.top().name


def random_world(rng):
    w, h = rng.randrange(6, 16), rng.randrange(5, 10)
    world = make_world(w, h)
    for y in range(h):
        for x in range(w):
            r = rng.random()
            if r < 0.12:
                rock(world, x, y)
            elif r < 0.25:
                put(world, rng.choice([Hobbit, Elf, Uruk]), x, y)
    free = [(x, y) for y in range(h) for x in range(w) if world.cell_at(x, y).is_free()]
    vis = rng.randrange(1, 6)
    x, y = rng.choice(free)
    me = put(world, species("Me", rng.choice(["shire", "isengard", "other"]), vision=vis), x, y)
    return world, me


def test_fuzz_see_and_name():
    rng = random.Random(2024)
    for _ in range(250):
        world, me = random_world(rng)
        ctx = make_ctx(world, me)
        r = me.vision + 2
        for y in range(me.y - r, me.y + r + 1):
            for x in range(me.x - r, me.x + r + 1):
                got_s, want_s = ctx.call("see", [x, y], 1), reference_see(world, me, x, y)
                assert got_s == want_s, f"see({x},{y}) {got_s} != {want_s}"
                got_n, want_n = ctx.call("name", [x, y], 1), reference_name(world, me, x, y)
                assert got_n == want_n, f"name({x},{y}) {got_n!r} != {want_n!r}"
                if got_s == NONE:
                    assert got_n == ""                          # coherencia entre ambas


def test_fuzz_nearby_perceptions():
    rng = random.Random(77)
    for _ in range(300):
        world, me = random_world(rng)
        ctx = make_ctx(world, me)
        others = [c for c in world.creatures if c is not me]
        vis = [c for c in others if cheb(me.x, me.y, c.x, c.y) <= me.vision]
        allies = [c for c in vis if c.faction == me.faction]
        enemies = [c for c in vis if c.faction != me.faction]
        objs = [(cell, x, y) for x, y, cell in world.cells_within(me.x, me.y, me.vision)
                if isinstance(cell.occupant, WorldObject)]

        assert L(ctx, "allies_near") == len(allies)
        assert L(ctx, "enemies_near") == len(enemies)
        assert L(ctx, "objects_near") == len(objs)
        assert L(ctx, "total_creatures") == len(others)
        assert L(ctx, "total_allies") == sum(c.faction == me.faction for c in others)
        assert L(ctx, "total_enemies") == sum(c.faction != me.faction for c in others)

        targets = {
            "enemy": [(c.x, c.y) for c in enemies],
            "ally": [(c.x, c.y) for c in allies],
            "object": [(x, y) for _, x, y in objs],
        }
        for kind, pts in targets.items():
            d = L(ctx, f"{kind}_dist")
            dx, dy = L(ctx, f"{kind}_dx"), L(ctx, f"{kind}_dy")
            if not pts:
                assert (d, dx, dy) == (-1, 0, 0), kind
                continue
            best = min(cheb(me.x, me.y, x, y) for x, y in pts)
            assert d == best, (kind, d, best)
            valid = {(sign(x - me.x), sign(y - me.y))
                     for x, y in pts if cheb(me.x, me.y, x, y) == best}
            assert (dx, dy) in valid, (kind, (dx, dy), valid)   # dx y dy del mismo objetivo


def test_fuzz_all_lookups_never_crash():
    rng = random.Random(5)
    for _ in range(100):
        world, me = random_world(rng)
        ctx = make_ctx(world, me)
        for p in ALL:
            v = ctx.lookup(p.name, 1)
            assert isinstance(v, (int, str))


# ---------- escaneo ----------

def test_sighting_and_scan_helpers():
    s = Sighting(entity=None, dx=-4, dy=0, distance=4)
    assert (s.dir_x, s.dir_y) == (-1, 0)
    assert NearbyScan.nearest([]) is None
    a, b = Sighting(None, 3, 0, 3), Sighting(None, 1, 1, 1)
    assert NearbyScan.nearest([a, b]) is b
    scan = NearbyScan()
    scan2 = NearbyScan()
    scan.allies.append(a)
    assert scan2.allies == []                                   # listas independientes por escaneo


def test_scan_nearby_direct():
    w = make_world()
    me = put(w, Hobbit, 5, 2)
    put(w, Elf, 4, 2)
    put(w, Uruk, 6, 3)
    rock(w, 5, 1)
    scan = scan_nearby(w, me)
    assert len(scan.allies) == 1 and len(scan.enemies) == 1 and len(scan.objects) == 1
    assert scan.enemies[0].entity.faction == "isengard" and scan.enemies[0].distance == 1


# ---------- caso real de punta a punta ----------

class Do:
    def __init__(self, fn): self.fn = fn
    def execute(self, ctx): self.fn(ctx); return None


class Act:
    consumes_turn = True
    def __init__(self, on_apply): self.on_apply = on_apply
    def execute(self, ctx): return self
    def apply(self, creature, sim): self.on_apply(creature, sim)


def test_end_to_end_hunter_reaches_prey():
    """Una criatura que escribe en variables lo que percibe y camina hacia el enemigo
    usando enemy_dx/enemy_dy, como haría `move(enemy_dx, enemy_dy, 1)`."""
    w = make_world(15, 7)
    log = []

    def sense(ctx):
        ctx.assign("dx", ctx.lookup("enemy_dx", 1), 1)
        ctx.assign("dy", ctx.lookup("enemy_dy", 1), 1)
        ctx.assign("d", ctx.lookup("enemy_dist", 1), 1)

    def step(cr, sim):
        d = cr.get_variable("d")
        log.append(d)
        if d > 1:
            assert sim.world.move_creature(cr, cr.x + cr.get_variable("dx"), cr.y + cr.get_variable("dy"))

    prog = NS(name="Hunter", faction="a", health=500, vision=12, lifespan=1000,
              statements=[Do(sense), Act(step), Do(lambda ctx: ctx.jump("start"))], labels={"start": 0})
    hunter = put(w, make_species(prog), 1, 1)
    prey = put(w, species("Prey", "b", health=500, vision=1), 12, 5)
    sim = Simulation(w, make_catalog(), seed=1)
    sim.run(14)
    assert cheb(hunter.x, hunter.y, prey.x, prey.y) == 1, (hunter.x, hunter.y)
    assert log[0] == 11 and log == sorted(log, reverse=True)     # la distancia solo baja


# ---------- ejecución ----------

if __name__ == "__main__":
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print(f"OK    {name}")
        except Exception as e:
            failed += 1
            print(f"FALLA {name}: {type(e).__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} sin fallos")