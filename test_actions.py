# test_actions.py  ->  python test_actions.py
from types import SimpleNamespace as NS

from shared.errors import InstinctRuntimeError
from simulation.catalog_builder import build_catalog
from simulation.simulation import Simulation
from simulation.turn_context import TurnContext
from actions.base import Action
from actions.wait import Wait
from actions.move import Move
from actions.attack import Attack
from actions.consume import Consume
from actions.reproduce import Reproduce
from actions.roar import Roar
from actions.say import Say
from world.cell import Cell
from world.species import make_species
from world.terrain import Terrain, TerrainType
from world.terrain_factory import make_terrain_class
from world.world import World
from world.world_object import ObjectType, WorldObject


# ---------- nodos falsos del AST (los de tu compañero los sustituirán) ----------

class Do:
    def __init__(self, fn): self.fn = fn
    def execute(self, ctx): self.fn(ctx); return None


class Goto:
    def __init__(self, label="start"): self.label = label
    def execute(self, ctx): ctx.jump(self.label); return None


class Call:
    """ActionCall falso: los argumentos pueden ser valores o funciones de ctx."""
    def __init__(self, name, *args, line=1):
        self.name, self.args, self.line = name, args, line
    def execute(self, ctx):
        values = [a(ctx) if callable(a) else a for a in self.args]
        return ctx.make_action(self.name, values, self.line)


# ---------- utilidades ----------

def program(name, faction="f", statements=None, health=100, vision=3, lifespan=1000, labels=None):
    return NS(name=name, faction=faction, health=health, vision=vision, lifespan=lifespan,
              statements=statements or [], labels=labels or {"start": 0})


def species(name, faction="f", **kw):
    return make_species(program(name, faction, **kw))


def make_world(width=12, height=5):
    grass = TerrainType("Grass", ".", 100, 2)
    return World("t", [[Cell(Terrain(grass)) for _ in range(width)] for _ in range(height)])


def put(world, sp, x, y, health=None):
    c = sp(health)
    assert world.place_creature(c, x, y), f"no se pudo colocar en ({x},{y})"
    return c


def rock(world, x, y, reserve=100):
    world.cell_at(x, y).place(WorldObject(ObjectType("Rock", "*", reserve)))


def set_terrain(world, x, y, kind):
    cls = make_terrain_class(kind)
    world.grid[y][x] = Cell(cls(kind))


WATER = TerrainType("Water", "~", 50, 0, {"walkable": False})
LAVA = TerrainType("Lava", "^", 50, 0, {"damage": 10})


def new_sim(world, seed=1):
    return Simulation(world, build_catalog(), seed=seed)


def raises_runtime(fn, line=None):
    try:
        fn()
    except InstinctRuntimeError as e:
        if line is not None:
            assert e.line == line, f"línea {e.line} != {line}"
        return e
    raise AssertionError("se esperaba InstinctRuntimeError")


Hobbit = species("Hobbit", "shire")
Uruk = species("Uruk", "isengard")


# ---------- metadatos y catálogo ----------

def test_action_metadata():
    expected = {Wait: ("wait", 1, True), Move: ("move", 3, True), Attack: ("attack", 3, True),
                Consume: ("consume", 4, True), Reproduce: ("reproduce", 3, True),
                Roar: ("roar", 1, True), Say: ("say", 1, False)}
    for cls, (name, arity, consumes) in expected.items():
        assert (cls.name, cls.arity, cls.consumes_turn) == (name, arity, consumes), cls
        assert issubclass(cls, Action)
    try:
        Action()
        assert False, "Action debe ser abstracta"
    except TypeError:
        pass


def test_catalog_has_all_actions():
    c = build_catalog()
    for n, a in (("wait", 1), ("move", 3), ("attack", 3), ("consume", 4),
                 ("reproduce", 3), ("roar", 1), ("say", 1)):
        assert c.has_action(n) and c.action_arity(n) == a, n
    assert len(c.perception_names()) == 31


def test_make_action_through_turn_context():
    w = make_world()
    h = put(w, Hobbit, 1, 1)
    cat = build_catalog()
    ctx = TurnContext(h, w, cat, Simulation(w, cat, seed=1))
    a = ctx.make_action("move", [1, 0, 2], 9)
    assert isinstance(a, Move) and (a.dx, a.dy, a.speed, a.line) == (1, 0, 2, 9)
    assert isinstance(ctx.make_action("say", ["hola"], 3), Say)
    raises_runtime(lambda: ctx.make_action("move", [2, 0, 1], 12), line=12)   # dx inválido


def test_make_action_wrong_arity():
    w = make_world()
    h = put(w, Hobbit, 1, 1)
    cat = build_catalog()
    ctx = TurnContext(h, w, cat, Simulation(w, cat, seed=1))
    try:
        ctx.make_action("move", [1, 0], 5)
        assert False
    except InstinctRuntimeError as e:
        assert e.line == 5
    except TypeError:
        raise AssertionError("make_action debe validar la aridad (añade el chequeo de len(args))")


# ---------- validación de argumentos ----------

def test_argument_validation():
    bad = [
        lambda: Move(2, 0, 1, line=9), lambda: Move(0, -2, 1, line=9),
        lambda: Move("a", 0, 1, line=9), lambda: Move(0, 0, "x", line=9),
        lambda: Move(1.5, 0, 1, line=9), lambda: Move(True, 0, 1, line=9),
        lambda: Attack(0, 3, 5, line=9), lambda: Attack(1, 0, "5", line=9),
        lambda: Consume(0, 0, 5, "h", line=9), lambda: Consume(5, 0, 5, 5, line=9),
        lambda: Reproduce(1, 0, "x", line=9), lambda: Reproduce(0, 2, 5, line=9),
        lambda: Wait("3", line=9),
    ]
    for fn in bad:
        raises_runtime(fn, line=9)
    for d in (-1, 0, 1):                                # direcciones válidas
        Move(d, d, 1); Attack(d, 0, 1); Consume(0, d, 1, 1); Reproduce(d, d, 1)
    Roar("x"); Roar(5); Roar(""); Say("x"); Say(42)     # roar y say aceptan cualquier valor


# ---------- Wait ----------

def test_wait():
    w = make_world()
    h = put(w, Hobbit, 1, 1)
    sim = new_sim(w)
    Wait(3).apply(h, sim)
    assert h.rest_one_turn() and h.rest_one_turn() and not h.rest_one_turn()   # n-1 turnos dormida
    for n in (1, 0, -5):                                # n < 1 cuenta como 1
        Wait(n).apply(h, sim)
        assert not h.rest_one_turn(), n


# ---------- Move ----------

def test_move_basic():
    w = make_world()
    h = put(w, Hobbit, 0, 0)
    Move(1, 0, 3).apply(h, new_sim(w))
    assert (h.x, h.y) == (3, 0)
    assert w.cell_at(0, 0).is_free() and w.cell_at(3, 0).occupant is h
    Move(1, 1, 2).apply(h, new_sim(w))                  # diagonal
    assert (h.x, h.y) == (5, 2)
    Move(-1, 0, 2).apply(h, new_sim(w))
    assert (h.x, h.y) == (3, 2)


def test_move_noops():
    w = make_world()
    h = put(w, Hobbit, 2, 2)
    sim = new_sim(w)
    for m in (Move(0, 0, 3), Move(1, 0, 0), Move(1, 0, -2)):
        m.apply(h, sim)
        assert (h.x, h.y) == (2, 2)


def test_move_stops_before_obstacles():
    w = make_world()
    rock(w, 3, 0)
    h = put(w, Hobbit, 0, 0)
    Move(1, 0, 5).apply(h, new_sim(w))
    assert h.x == 2 and w.cell_at(3, 0).occupant.name == "Rock"      # se detiene ANTES de la roca
    put(w, Uruk, 6, 2)
    c = put(w, Hobbit, 4, 2)
    Move(1, 0, 4).apply(c, new_sim(w))
    assert c.x == 5                                                  # antes de la criatura
    e = put(w, Hobbit, 10, 4)
    Move(1, 0, 5).apply(e, new_sim(w))
    assert e.x == 11                                                 # el borde del mapa detiene
    Move(0, 1, 3).apply(e, new_sim(w))
    assert e.y == 4


def test_move_blocked_at_start_stays():
    w = make_world()
    rock(w, 1, 0)
    h = put(w, Hobbit, 0, 0)
    Move(1, 0, 3).apply(h, new_sim(w))
    assert (h.x, h.y) == (0, 0)


def test_move_water_blocks():
    w = make_world()
    set_terrain(w, 2, 0, WATER)
    h = put(w, Hobbit, 0, 0)
    Move(1, 0, 5).apply(h, new_sim(w))
    assert h.x == 1


def test_move_lava_hurts_and_can_kill():
    w = make_world()
    set_terrain(w, 1, 0, LAVA)
    set_terrain(w, 2, 0, LAVA)
    h = put(w, Hobbit, 0, 0, health=25)
    Move(1, 0, 1).apply(h, new_sim(w))
    assert (h.x, h.health) == (1, 15)
    Move(1, 0, 1).apply(h, new_sim(w))
    assert (h.x, h.health) == (2, 5)

    w2 = make_world()
    for x in (1, 2):
        set_terrain(w2, x, 0, LAVA)
    d = put(w2, Hobbit, 0, 0, health=15)
    Move(1, 0, 5).apply(d, new_sim(w2))                              # muere en el 2.º paso
    assert not d.alive and d not in w2.creatures
    assert d.x == 2 and w2.cell_at(2, 0).is_free()                   # no siguió avanzando


# ---------- Attack ----------

def test_attack_creature_and_kill():
    w = make_world()
    a = put(w, Hobbit, 1, 1)
    v = put(w, Uruk, 2, 1, health=100)
    Attack(1, 0, 30).apply(a, new_sim(w))
    assert v.health == 70 and a.health == 100
    Attack(1, 0, 500).apply(a, new_sim(w))
    assert not v.alive and v not in w.creatures and w.cell_at(2, 1).is_free()
    assert w.cell_at(2, 1).top() is w.cell_at(2, 1).terrain          # queda solo el terreno


def test_attack_diagonal():
    w = make_world()
    a = put(w, Hobbit, 1, 1)
    v = put(w, Uruk, 2, 2)
    Attack(1, 1, 10).apply(a, new_sim(w))
    assert v.health == 90


def test_attack_object_and_terrain():
    w = make_world()
    rock(w, 2, 1)
    a = put(w, Hobbit, 1, 1)
    Attack(1, 0, 30).apply(a, new_sim(w))
    assert w.cell_at(2, 1).occupant.reserve == 70
    Attack(1, 0, 100).apply(a, new_sim(w))
    assert w.cell_at(2, 1).occupant.is_empty()                       # aún está: se retira al fin del tick
    sim = new_sim(w)
    sim._apply_natural_laws()
    assert w.cell_at(2, 1).occupant is None

    Attack(0, 1, 40).apply(a, new_sim(w))                            # terreno de la casilla vecina
    assert w.cell_at(1, 2).terrain.reserve == 60
    Attack(0, 1, 999).apply(a, new_sim(w))
    assert w.cell_at(1, 2).terrain.reserve == 0                      # nunca negativa


def test_attack_self_cell_hits_terrain_not_self():
    w = make_world()
    a = put(w, Hobbit, 3, 3, health=50)
    Attack(0, 0, 25).apply(a, new_sim(w))
    assert a.health == 50 and a.alive
    assert w.cell_at(3, 3).terrain.reserve == 75


def test_attack_outside_map_does_nothing():
    w = make_world()
    a = put(w, Hobbit, 0, 0)
    Attack(-1, 0, 50).apply(a, new_sim(w))
    Attack(0, -1, 50).apply(a, new_sim(w))
    assert a.health == 100 and a.alive


# ---------- Consume ----------

def test_consume_terrain_under_self():
    w = make_world()
    h = put(w, Hobbit, 4, 2, health=50)
    Consume(0, 0, 10, 10).apply(h, new_sim(w))                       # second_breakfast del hobbit
    assert h.health == 60 and w.cell_at(4, 2).terrain.reserve == 90
    Consume(0, 0, 3, 3).apply(h, new_sim(w))                         # raíces del ent
    assert h.health == 63 and w.cell_at(4, 2).terrain.reserve == 87


def test_consume_has_no_cap_and_unrelated_heal():
    w = make_world()
    h = put(w, Hobbit, 4, 2, health=50)
    Consume(0, 0, 1, 500).apply(h, new_sim(w))                       # heal no se relaciona con damage
    assert h.health == 550


def test_consume_creature_and_kill_still_heals():
    w = make_world()
    a = put(w, Uruk, 1, 1, health=50)
    v = put(w, Hobbit, 2, 1, health=40)
    Consume(1, 0, 15, 15).apply(a, new_sim(w))                       # bite del uruk
    assert v.health == 25 and a.health == 65
    Consume(1, 0, 100, 7).apply(a, new_sim(w))
    assert not v.alive and v not in w.creatures and a.health == 72


def test_consume_rock_mining():
    w = make_world()
    rock(w, 2, 1)
    d = put(w, Hobbit, 1, 1, health=100)
    Consume(1, 0, 20, 20).apply(d, new_sim(w))
    assert w.cell_at(2, 1).occupant.reserve == 80 and d.health == 120


def test_consume_outside_map_gives_nothing():
    w = make_world()
    h = put(w, Hobbit, 0, 0, health=50)
    Consume(-1, 0, 10, 10).apply(h, new_sim(w))
    assert h.health == 50                                            # sin objetivo no hay curación


def test_consume_is_an_attack():
    assert issubclass(Consume, Attack)


# ---------- Reproduce ----------

def test_reproduce_success():
    w = make_world()
    m = put(w, Hobbit, 3, 2, health=60)
    m.set_variable("home_x", 3)
    sim = new_sim(w)
    Reproduce(1, 0, 20).apply(m, sim)
    assert m.health == 40
    child = w.cell_at(4, 2).occupant
    assert child is not None and type(child) is type(m)              # misma especie
    assert child.health == 20 and child.age == 0 and child.alive
    assert (child.x, child.y) == (4, 2) and child in w.creatures
    assert not child.has_variable("home_x")                          # no hereda variables
    assert child._pc == type(child)._program.labels["start"]
    assert child.faction == m.faction


def test_reproduce_aborts_leave_mother_untouched():
    w = make_world()
    m = put(w, Hobbit, 3, 2, health=60)
    rock(w, 4, 2)
    put(w, Uruk, 2, 2)
    set_terrain(w, 3, 1, WATER)
    n = len(w.creatures)
    sim = new_sim(w)
    for r in (Reproduce(1, 0, 20),      # roca
              Reproduce(-1, 0, 20),     # criatura
              Reproduce(0, -1, 20),     # agua: no se nace donde no se pisa
              Reproduce(0, 0, 20),      # su propia casilla
              Reproduce(1, 0, 0),       # cría sin vida
              Reproduce(1, 0, -5),
              Reproduce(1, 1, 60),      # la madre necesita MÁS de 'health'
              Reproduce(1, 1, 99)):
        r.apply(m, sim)
        assert m.health == 60 and len(w.creatures) == n, r.__dict__
    edge = put(w, Hobbit, 0, 0, health=60)
    Reproduce(-1, -1, 20).apply(edge, sim)                           # fuera del mapa
    assert edge.health == 60 and len(w.creatures) == n + 1


def test_reproduce_needs_strictly_more_health():
    w = make_world()
    m = put(w, Hobbit, 3, 2, health=20)
    Reproduce(1, 0, 20).apply(m, new_sim(w))
    assert m.health == 20 and w.cell_at(4, 2).is_free()
    m.gain(1)
    Reproduce(1, 0, 20).apply(m, new_sim(w))
    assert m.health == 1 and w.cell_at(4, 2).occupant.health == 20


# ---------- Roar y Say ----------

def test_roar():
    w = make_world()
    r = put(w, Hobbit, 2, 2)
    l = put(w, Hobbit, 4, 2)
    cat = build_catalog()
    sim = Simulation(w, cat, seed=1)
    Roar("hola").apply(r, sim)
    Roar(42).apply(r, sim)
    assert sim.roars_heard_by(l) == []                               # el mismo tick no se oye
    sim._roars_last, sim._roars_now = sim._roars_now, []
    ctx = TurnContext(l, w, cat, sim)
    assert ctx.lookup("roars_near", 1) == 2 and ctx.lookup("last_roar", 1) == "42"


def test_say():
    w = make_world()
    h = put(w, Hobbit, 2, 3)
    sim = new_sim(w)
    Say("meat is back on the menu").apply(h, sim)
    Say(7).apply(h, sim)
    assert "meat is back on the menu" in sim.logs[-2] and "Hobbit" in sim.logs[-2]
    assert "7" in sim.logs[-1]


# ---------- acciones dentro de la simulación real ----------

def test_sim_hobbit_eats():
    w = make_world()
    h = put(w, species("Eater", "x", statements=[Call("consume", 0, 0, 10, 10), Goto()]), 4, 2, health=50)
    new_sim(w).step()
    assert h.health == 59                                            # +10 consume, -1 ley natural
    assert w.cell_at(4, 2).terrain.reserve == 92                     # -10 y regen +2


def test_sim_fight_to_death():
    w = make_world()
    hit = lambda ctx: ctx.lookup("enemy_dx", 1)
    hity = lambda ctx: ctx.lookup("enemy_dy", 1)
    A = species("A", "a", statements=[Call("attack", hit, hity, 30), Goto()])
    B = species("B", "b", statements=[Call("wait", 1), Goto()])
    a, b = put(w, A, 2, 2), put(w, B, 3, 2)
    sim = new_sim(w)
    sim.run(6)
    assert not b.alive and b not in w.creatures and a.alive
    assert w.cell_at(3, 2).is_free()


def test_sim_runtime_error_in_action_kills():
    w = make_world()
    bad = put(w, species("Bad", "b", statements=[Call("move", 5, 0, 1, line=7)]), 1, 1)
    good = put(w, species("Good", "g", statements=[Call("wait", 1), Goto()]), 6, 3)
    sim = new_sim(w)
    sim.step()
    assert not bad.alive and bad not in w.creatures and w.cell_at(1, 1).is_free()
    assert good.alive
    assert any("línea 7" in m for m in sim.logs), sim.logs


def test_sim_say_does_not_consume_turn():
    w = make_world()
    h = put(w, species("Talker", "t", statements=[
        Call("say", "hola"), Call("move", 1, 0, 1), Goto()]), 0, 0)
    sim = new_sim(w)
    sim.step()
    assert h.x == 1 and any("hola" in m for m in sim.logs)           # say + move en el mismo tick


def test_sim_wait_sleeps_real_turns():
    w = make_world()
    h = put(w, species("Sleeper", "s", statements=[
        Call("move", 1, 0, 1), Call("wait", 3), Goto()]), 0, 0)
    sim = new_sim(w)
    xs = []
    for _ in range(5):
        sim.step()
        xs.append(h.x)
    assert xs == [1, 1, 1, 1, 2], xs                                 # wait(3): actúa, duerme 2, actúa


def test_sim_wait_does_not_protect_from_attacks_or_age():
    w = make_world()
    s = put(w, species("Sleeper", "s", statements=[Call("wait", 50), Goto()], lifespan=1000), 2, 2, health=100)
    hit = lambda ctx: ctx.lookup("enemy_dx", 1)
    hity = lambda ctx: ctx.lookup("enemy_dy", 1)
    put(w, species("Hitter", "h", statements=[Call("attack", hit, hity, 10), Goto()]), 3, 2)
    sim = new_sim(w)
    sim.run(3)
    assert s.health < 100 - 3 * 10 + 1 and s.age == 3                # dormida, pero herida y envejeciendo


def test_sim_reproduce_newborn_waits_a_tick():
    w = make_world()
    P = species("P", "p", statements=[Call("reproduce", 1, 0, 20), Goto()], health=60)
    m = put(w, P, 3, 2)
    sim = new_sim(w)
    sim.step()
    assert len(w.creatures) == 2
    child = w.cell_at(4, 2).occupant
    assert child._pc == 0                                            # no jugó en el tick que nació
    assert (child.health, child.age) == (19, 1)                      # sí sufrió las leyes de fin de tick
    sim.step()
    assert child._pc == 1                                            # ahora sí jugó (y abortó: 19 <= 20)
    assert len(w.creatures) == 2


def test_sim_roar_heard_next_tick_with_real_actions():
    w = make_world()
    S = species("S", "x", statements=[Call("roar", "khazad ai-menu"), Goto()])
    heard = []
    L = species("L", "x", statements=[
        Do(lambda ctx: heard.append(ctx.lookup("last_roar", 1))), Call("wait", 1), Goto()])
    put(w, S, 2, 2)
    put(w, L, 4, 2)
    sim = new_sim(w, seed=3)
    sim.run(3)
    assert heard[0] == "" and "khazad ai-menu" in heard[1:]


def _walkers(seed, ticks=40):
    w = make_world()
    r = lambda ctx: ctx.lookup("random", 1) % 3 - 1
    W = species("W", "w", statements=[Call("move", r, r, 1), Goto()])
    cs = [put(w, W, i, 2) for i in range(8)]
    sim = new_sim(w, seed)
    sim.run(ticks)
    return [(c.x, c.y) for c in cs]


def test_sim_same_seed_is_identical():
    assert _walkers(11) == _walkers(11)
    assert any(_walkers(s) != _walkers(11) for s in range(1, 6))


def test_sim_population_with_real_actions():
    w = make_world(15, 9)
    Breeder = species("Breeder", "b", health=80, lifespan=200, statements=[
        Do(lambda ctx: None),
        Call("consume", 0, 0, 5, 5),
        Call("reproduce", 1, 0, 25),
        Call("reproduce", 0, 1, 25),
        Call("reproduce", -1, 0, 25),
        Goto(),
    ])
    put(w, Breeder, 7, 4)
    sim = new_sim(w, seed=2)
    sim.run(30)
    assert len(w.creatures) > 1                                      # la población crece
    seen = set()
    for c in w.creatures:
        assert c.alive and w.cell_at(c.x, c.y).occupant is c        # grilla y lista coherentes
        assert (c.x, c.y) not in seen
        seen.add((c.x, c.y))
    assert not [m for m in sim.logs if "muere" in m]                 # ningún error de ejecución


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