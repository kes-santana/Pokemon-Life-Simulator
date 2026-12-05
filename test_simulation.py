# test_simulation.py  ->  python test_simulation.py
from types import SimpleNamespace as NS

from shared.catalog import Catalog
from shared.errors import InstinctRuntimeError
from perceptions.constants import CONSTANTS, NONE, GROUND, OBJECT, ALLY, ENEMY
from perceptions.functions import See, Name
from perceptions.self_perceptions import SELF_PERCEPTIONS
from perceptions.world_perceptions import WORLD_PERCEPTIONS
from perceptions.nearby_perceptions import NEARBY_PERCEPTIONS
from simulation.simulation import Simulation
from simulation.turn_context import TurnContext
from world.cell import Cell
from world.species import make_species
from world.terrain import Terrain, TerrainType
from world.world import World
from world.world_object import ObjectType, WorldObject


class Skip(Exception):
    pass


# ---------- piezas falsas: solo lo que aún no existe (acciones y AST) ----------

EVENTS = []          # (tick, etiqueta, x, y) de cada acción aplicada


class Do:
    """Línea falsa del AST: ejecuta una función con el ctx y no devuelve acción."""
    def __init__(self, fn):
        self.fn = fn
    def execute(self, ctx):
        self.fn(ctx)
        return None


class Act:
    """Línea falsa que ES una acción (hace de ActionCall + Action)."""
    def __init__(self, label, consumes=True, on_apply=None):
        self.label, self.consumes_turn, self.on_apply = label, consumes, on_apply
    def execute(self, ctx):
        return self
    def apply(self, creature, sim):
        EVENTS.append((sim.tick, self.label, creature.x, creature.y))
        if self.on_apply:
            self.on_apply(creature, sim)


class FakeMove:
    name, arity, consumes_turn = "move", 3, True
    def __init__(self, dx, dy, speed, line=0):
        self.args, self.line = (dx, dy, speed), line


def jump_start(ctx):
    ctx.jump("start")


def program(name, faction, statements, health=100, vision=3, lifespan=1000, labels=None):
    return NS(name=name, faction=faction, health=health, vision=vision,
              lifespan=lifespan, statements=statements, labels=labels or {"start": 0})


# ---------- utilidades ----------

def make_catalog():
    c = Catalog()
    for name, value in CONSTANTS.items():
        c.register_constant(name, value)
    c.register_function(See())
    c.register_function(Name())
    for p in [*SELF_PERCEPTIONS, *WORLD_PERCEPTIONS, *NEARBY_PERCEPTIONS]:
        c.register_perception(p)
    return c


def make_world(width=12, height=5):
    grass = TerrainType("Grass", ".", 100, 2)
    return World("t", [[Cell(Terrain(grass)) for _ in range(width)] for _ in range(height)])


def spawn(world, species, x, y, health=None):
    c = species(health)
    assert world.place_creature(c, x, y), f"no se pudo colocar en ({x},{y})"
    return c


def sim_for(world, seed=1):
    EVENTS.clear()
    return Simulation(world, make_catalog(), seed=seed)


def ctx_for(world, creature, seed=1):
    return TurnContext(creature, world, make_catalog(), Simulation(world, make_catalog(), seed=seed))


# ---------- catálogo y TurnContext ----------

def test_catalog_contents():
    c = make_catalog()
    assert len(c.perception_names()) == 31, len(c.perception_names())   # 10 + 7 + 14
    assert c.has_function("see") and c.function_arity("see") == 2
    assert c.function_arity("name") == 2
    assert c.has_constant("ENEMY") and c.is_readonly("health") and c.is_readonly("GROUND")
    assert not c.is_known("steps")
    try:
        c.register_constant("health", 1)           # nombre ya usado por una percepción
        assert False
    except ValueError:
        pass


def test_turn_context_basic():
    w = make_world()
    Hobbit = make_species(program("Hobbit", "shire", [], health=60, labels={"start": 0, "other": 2}))
    h = spawn(w, Hobbit, 5, 2)
    ctx = ctx_for(w, h)

    assert ctx.lookup("health", 1) == 60 and ctx.lookup("GROUND", 1) == 0
    assert (ctx.lookup("x", 1), ctx.lookup("y", 1)) == (5, 2)
    assert ctx.lookup("species", 1) == "Hobbit" and ctx.lookup("faction", 1) == "shire"
    assert ctx.lookup("terrain_here", 1) == "Grass" and ctx.lookup("reserve_here", 1) == 100
    assert (ctx.lookup("width", 1), ctx.lookup("height", 1), ctx.lookup("tick", 1)) == (12, 5, 0)
    assert ctx.lookup("total_creatures", 1) == 0               # sola en el mapa

    try:
        ctx.lookup("steps", 3); assert False                   # variable sin asignar
    except InstinctRuntimeError as e:
        assert e.line == 3
    ctx.assign("steps", 4, 1)
    assert ctx.lookup("steps", 1) == 4 and h.get_variable("steps") == 4
    try:
        ctx.assign("health", 1, 2); assert False               # percepción: solo lectura
    except InstinctRuntimeError:
        pass

    ctx.jump("other")
    assert h._pc == 2

    c = ctx.catalog
    c.register_action(FakeMove)
    act = ctx.make_action("move", [1, 0, 2], 9)
    assert act.args == (1, 0, 2) and act.line == 9


def test_nearby_perceptions_real_world():
    w = make_world()
    Hobbit = make_species(program("Hobbit", "shire", []))
    Uruk = make_species(program("Uruk", "isengard", []))
    h = spawn(w, Hobbit, 5, 2)
    spawn(w, Hobbit, 4, 2)                     # aliado a distancia 1
    spawn(w, Uruk, 7, 2)                       # enemigo a distancia 2
    spawn(w, Uruk, 11, 4)                      # enemigo fuera de visión (dist 6)
    w.cell_at(5, 0).place(WorldObject(ObjectType("Rock", "*", 100)))   # objeto a distancia 2
    ctx = ctx_for(w, h)
    L = lambda n: ctx.lookup(n, 1)

    assert (L("enemy_dist"), L("enemy_dx"), L("enemy_dy")) == (2, 1, 0)
    assert (L("ally_dist"), L("ally_dx"), L("ally_dy")) == (1, -1, 0)
    assert (L("object_dist"), L("object_dx"), L("object_dy")) == (2, 0, -1)
    assert (L("enemies_near"), L("allies_near"), L("objects_near")) == (1, 1, 1)
    assert (L("total_creatures"), L("total_allies"), L("total_enemies")) == (3, 1, 2)
    assert (L("roars_near"), L("last_roar")) == (0, "")
    assert ctx.nearby() is ctx.nearby()                        # caché dentro del turno

    solo = spawn(make_world(), Hobbit, 1, 1)                   # sin nadie cerca
    c2 = ctx_for(solo and w, solo) if False else None
    w2 = make_world(); lone = spawn(w2, Hobbit, 1, 1); ctx2 = ctx_for(w2, lone)
    assert ctx2.lookup("enemy_dist", 1) == -1 and ctx2.lookup("enemy_dx", 1) == 0
    assert ctx2.lookup("ally_dist", 1) == -1 and ctx2.lookup("enemies_near", 1) == 0


def test_see_and_name():
    w = make_world()
    Hobbit = make_species(program("Hobbit", "shire", []))
    Uruk = make_species(program("Uruk", "isengard", []))
    h = spawn(w, Hobbit, 5, 2)
    spawn(w, Hobbit, 4, 2); spawn(w, Uruk, 7, 2); spawn(w, Uruk, 11, 4)
    w.cell_at(5, 0).place(WorldObject(ObjectType("Rock", "*", 100)))
    ctx = ctx_for(w, h)
    see = lambda x, y: ctx.call("see", [x, y], 1)
    name = lambda x, y: ctx.call("name", [x, y], 1)

    assert see(7, 2) == ENEMY and see(4, 2) == ALLY and see(5, 2) == ALLY   # la propia casilla
    assert see(5, 0) == OBJECT and see(6, 2) == GROUND
    assert see(11, 4) == NONE                                    # fuera del radio
    assert name(7, 2) == "Uruk" and name(5, 0) == "Rock" and name(6, 2) == "Grass"
    assert name(11, 4) == ""

    b = spawn(w, Hobbit, 0, 0)                                   # pegada al borde
    cb = ctx_for(w, b)
    assert cb.call("see", [-1, 0], 1) == OBJECT                  # el borde es un muro
    assert cb.call("see", [-3, 0], 1) == OBJECT
    assert cb.call("see", [-4, 0], 1) == NONE                    # fuera del radio gana
    assert cb.call("name", [-1, 0], 1) == ""
    try:
        cb.call("see", ["a", 0], 7); assert False
    except InstinctRuntimeError as e:
        assert e.line == 7


def test_random_is_seeded_and_uncached():
    w = make_world()
    h = spawn(w, make_species(program("Hobbit", "shire", [])), 1, 1)
    seq = lambda seed: [ctx_for(w, h, seed).lookup("random", 1) for _ in range(1)] and \
        (lambda c: [c.lookup("random", 1) for _ in range(300)])(ctx_for(w, h, seed))
    a, b = seq(5), seq(5)
    assert a == b                                                # misma semilla, misma secuencia
    assert all(0 <= v <= 99 for v in a) and len(set(a)) > 20
    ctx = ctx_for(w, h, 5)
    assert any(ctx.lookup("random", 1) != ctx.lookup("random", 1) for _ in range(50))


# ---------- Simulation ----------

def test_pc_persists_between_turns():
    w = make_world()
    def count(ctx):
        v = ctx.lookup("steps", 1) if ctx.creature.has_variable("steps") else 0
        ctx.assign("steps", v + 1, 1)
    P = make_species(program("A", "a", [Do(count), Act("wait"), Do(jump_start)]))
    c = spawn(w, P, 1, 1)
    sim = sim_for(w)
    sim.run(3)
    assert c.get_variable("steps") == 3                          # retomó donde se quedó cada turno
    assert [e[1] for e in EVENTS] == ["wait"] * 3 and sim.tick == 3


def test_say_does_not_consume_turn():
    w = make_world()
    P = make_species(program("A", "a", [Act("say", consumes=False), Act("move"), Do(jump_start)]))
    spawn(w, P, 1, 1)
    sim_for(w).step()
    assert [e[1] for e in EVENTS] == ["say", "move"]             # las dos en el mismo tick


def test_hundred_line_limit():
    w = make_world()
    calls = []
    def loop(ctx):
        calls.append(1); ctx.jump("start")
    spawn(w, make_species(program("A", "a", [Do(loop)])), 1, 1)
    sim_for(w).step()                                            # no debe congelarse
    assert len(calls) == 100


def test_end_of_program_restarts_from_start():
    w = make_world()
    calls = []
    spawn(w, make_species(program("A", "a", [Do(lambda ctx: calls.append(1))])), 1, 1)
    sim = sim_for(w)
    sim.run(2)
    assert len(calls) == 2


def test_sleep_with_wait_n():
    w = make_world()
    sleeper = lambda cr, sim: cr.fall_asleep(3)
    spawn(w, make_species(program("A", "a", [Act("wait3", on_apply=sleeper), Do(jump_start)])), 1, 1)
    sim = sim_for(w)
    sim.run(4)
    assert [e[0] for e in EVENTS] == [0, 3]                      # actúa, duerme 2 ticks, actúa


def test_natural_laws():
    w = make_world()
    P = make_species(program("A", "a", [Act("w"), Do(jump_start)], health=10, lifespan=3))
    c = spawn(w, P, 1, 1)
    w.cell_at(3, 3).terrain.receive_hit(30)
    w.cell_at(4, 4).place(WorldObject(ObjectType("Rock", "*", 100)))
    w.cell_at(4, 4).occupant.receive_hit(1000)                   # roca agotada
    sim = sim_for(w)

    sim.step()
    assert c.health == 9 and c.age == 1                          # -1 vida, +1 edad
    assert w.cell_at(3, 3).terrain.reserve == 72                 # 70 + regen 2
    assert w.cell_at(4, 4).occupant is None                      # el objeto agotado desapareció
    sim.run(2)
    assert not c.alive and w.creatures == [] and sim.extinct     # edad 3 >= lifespan 3


def test_death_by_health():
    w = make_world()
    c = spawn(w, make_species(program("A", "a", [Act("w"), Do(jump_start)], health=2)), 1, 1)
    sim = sim_for(w)
    sim.run(2)
    assert not c.alive and w.cell_at(1, 1).is_free()


def test_runtime_error_kills_and_logs():
    w = make_world()
    def boom(ctx): raise InstinctRuntimeError("división por cero", 4)
    good = spawn(w, make_species(program("Good", "g", [Act("w"), Do(jump_start)])), 1, 1)
    bad = spawn(w, make_species(program("Bad", "b", [Do(boom)])), 3, 3)
    sim = sim_for(w)
    sim.step()
    assert not bad.alive and bad not in w.creatures and w.cell_at(3, 3).is_free()
    assert good.alive                                            # el resto sigue
    assert any("división por cero" in m for m in sim.logs), sim.logs


def test_newborn_does_not_play_that_tick():
    w = make_world()
    Child = make_species(program("Child", "p", [Act("child_turn"), Do(jump_start)]))
    def birth(ctx):
        if not ctx.creature.has_variable("born"):
            assert ctx.sim.spawn(Child, ctx.creature.x + 1, ctx.creature.y, 5)
            ctx.creature.set_variable("born", 1)
    Parent = make_species(program("Parent", "p", [Do(birth), Act("parent_turn"), Do(jump_start)]))
    spawn(w, Parent, 1, 1)
    sim = sim_for(w)
    sim.step()
    assert len(w.creatures) == 2
    assert "child_turn" not in [e[1] for e in EVENTS]            # nace y espera al tick siguiente
    sim.step()
    assert ("child_turn" in [e[1] for e in EVENTS])
    assert sim.spawn(Child, 1, 1, 5) is False                    # casilla ocupada: aborto natural
    assert sim.spawn(Child, 99, 99, 5) is False                  # fuera del mapa


def test_roars_heard_next_tick():
    w = make_world()
    def listen(ctx):
        ctx.assign("heard", ctx.lookup("roars_near", 1), 1)
        ctx.assign("text", ctx.lookup("last_roar", 1), 1)
    shouter = make_species(program("S", "x", [
        Do(lambda ctx: ctx.sim.emit_roar(ctx.creature, "hola")),
        Do(listen), Act("w"), Do(jump_start)]))
    listener = make_species(program("L", "x", [Do(listen), Act("w"), Do(jump_start)]))
    a = spawn(w, shouter, 2, 2)
    b = spawn(w, listener, 4, 2)          # cerca
    c = spawn(w, listener, 11, 4)         # lejos
    sim = sim_for(w)

    sim.step()
    assert b.get_variable("heard") == 0                          # nada se oye en el mismo tick
    sim.step()
    assert b.get_variable("heard") == 1 and b.get_variable("text") == "hola"
    assert c.get_variable("heard") == 0                          # fuera del radio de visión
    assert a.get_variable("heard") == 0                          # no se oye a sí misma


def test_same_seed_same_simulation():
    def order(seed):
        w = make_world()
        P = make_species(program("A", "a", [Act("w"), Do(jump_start)]))
        for i in range(6):
            spawn(w, P, i, 0)
        sim = sim_for(w, seed)
        sim.run(5)
        return [(e[0], e[2]) for e in EVENTS]
    assert order(7) == order(7)                                  # repetible
    assert any(order(s) != order(7) for s in range(1, 6))        # y la semilla sí importa


def test_catalog_builder_when_actions_exist():
    try:
        from simulation.catalog_builder import build_catalog
    except ImportError:
        raise Skip("actions/ aún no existe")
    c = build_catalog()
    assert len(c.perception_names()) == 31
    assert c.has_function("see") and c.has_constant("GROUND")
    for a in ("wait", "move", "attack", "consume", "reproduce", "roar", "say"):
        assert c.has_action(a), a


if __name__ == "__main__":
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print(f"OK    {name}")
        except Skip as s:
            print(f"SKIP  {name}: {s}")
        except Exception as e:
            failed += 1
            print(f"FALLA {name}: {type(e).__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} sin fallos")