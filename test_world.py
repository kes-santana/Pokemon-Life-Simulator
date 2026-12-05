# tests/test_world.py
# Ejecutar desde la raíz del proyecto:  python -m tests.test_world
from types import SimpleNamespace

from world.terrain import Terrain, TerrainType
from world.world_object import ObjectType, WorldObject   # ajusta si tu archivo se llama object.py
from world.cell import Cell
from world.world import World
from world.species import make_species
from world.creature import Creature


def fake_program(name="Hobbit", faction="shire", health=60, vision=2, lifespan=3):
    return SimpleNamespace(
        name=name, faction=faction, health=health, vision=vision, lifespan=lifespan,
        statements=["s0", "s1", "s2"], labels={"start": 0},
    )


def build_world():
    grass = TerrainType("Grass", ".", 100, 2)
    rock = ObjectType("Rock", "*", 100)
    grid = [[Cell(Terrain(grass)) for _ in range(5)] for _ in range(3)]
    grid[1][2].place(WorldObject(rock))          # roca en (2, 1)
    return World("test", grid)


def test_render_and_bounds():
    w = build_world()
    assert w.width == 5 and w.height == 3
    assert w.render() == ".....\n..*..\n....."
    assert w.in_bounds(4, 2) and not w.in_bounds(5, 0) and not w.in_bounds(-1, 0)
    assert w.cell_at(9, 9) is None
    assert World.distance(0, 0, 3, 1) == 3


def test_cells_within():
    w = build_world()
    assert len(list(w.cells_within(2, 1, 1))) == 9    # centro: 3x3
    assert len(list(w.cells_within(0, 0, 1))) == 4    # esquina: recortado al mapa
    assert len(list(w.cells())) == 15


def test_species_and_creature():
    Hobbit = make_species(fake_program())
    assert issubclass(Hobbit, Creature) and Hobbit.__name__ == "Hobbit"
    try:
        Creature()
        assert False, "Creature base no debe poder instanciarse"
    except TypeError:
        pass

    h = Hobbit()
    assert h.health == 60 and h.faction == "shire" and h.vision == 2
    assert Hobbit(health=20).health == 20
    h2 = Hobbit()
    h.set_variable("steps", 5)
    assert h.has_variable("steps") and not h2.has_variable("steps")   # memoria independiente


def test_pc():
    h = make_species(fake_program())()
    assert h.fetch_statement() == "s0"
    assert h.fetch_statement() == "s1"
    h.jump_to("start")
    assert h.fetch_statement() == "s0"
    h.fetch_statement(); h.fetch_statement()
    assert h.fetch_statement() is None        # fin del programa
    assert h.fetch_statement() == "s0"        # volvió a start


def test_sleep():
    h = make_species(fake_program())()
    h.fall_asleep(3)                          # este turno + 2 dormida
    assert h.rest_one_turn() and h.rest_one_turn() and not h.rest_one_turn()


def test_place_move_remove():
    w = build_world()
    h = make_species(fake_program())()
    assert w.place_creature(h, 0, 0)
    assert (h.x, h.y) == (0, 0) and w.creatures == [h]
    assert not w.place_creature(make_species(fake_program("Uruk", "isengard"))(), 0, 0)  # ocupada
    assert not w.place_creature(make_species(fake_program("Ent", "fangorn"))(), 2, 1)    # sobre roca
    assert not w.place_creature(make_species(fake_program("Dwarf", "erebor"))(), 9, 9)   # fuera

    assert w.move_creature(h, 1, 0)
    assert w.cell_at(0, 0).is_free() and w.cell_at(1, 0).occupant is h
    assert not w.move_creature(h, 2, 1)       # roca bloquea
    assert not w.move_creature(h, -1, 0)      # fuera del mapa
    assert not w.can_walk_at(2, 1) and w.can_walk_at(3, 1)

    w.remove_creature(h)
    assert w.creatures == [] and w.cell_at(1, 0).is_free() and not h.alive


def test_hits():
    w = build_world()
    h = make_species(fake_program())()
    w.place_creature(h, 0, 0)

    terrain = w.cell_at(3, 2).terrain
    terrain.receive_hit(30);  assert terrain.reserve == 70
    terrain.regenerate();     assert terrain.reserve == 72
    terrain.receive_hit(500); assert terrain.reserve == 0           # nunca negativa
    terrain.regenerate();     assert terrain.reserve == 2

    rock = w.cell_at(2, 1).occupant
    rock.receive_hit(100); assert rock.is_empty()
    w.cell_at(2, 1).clear()
    assert w.cell_at(2, 1).top() is w.cell_at(2, 1).terrain         # queda solo terreno

    h.receive_hit(1000)
    w.remove_if_dead(h)
    assert h not in w.creatures and w.cell_at(0, 0).is_free()


def test_natural_laws():
    w = build_world()
    h = make_species(fake_program(lifespan=3, health=10))()
    w.place_creature(h, 0, 0)
    for _ in range(2):
        h.age_one_tick()
        assert not h.should_die()
    h.age_one_tick()
    assert h.age == 3 and h.health == 7 and h.should_die()          # muere de vieja

def test_lava():
    from world.terrain_factory import make_terrain_class
    lava = TerrainType("Lava", "^", 50, 0, {"damage": 10})
    Lava = make_terrain_class(lava)
    grass = TerrainType("Grass", ".", 100, 2)
    w = World("t", [[Cell(Terrain(grass)), Cell(Lava(lava))]])
    h = make_species(fake_program(health=25))()
    w.place_creature(h, 0, 0)
    assert w.move_creature(h, 1, 0)         # la lava se pisa
    assert h.health == 15                    # y hiere
    w.move_creature(h, 0, 0); w.move_creature(h, 1, 0)
    assert h.health == 5
    w.move_creature(h, 0, 0); w.move_creature(h, 1, 0)
    assert not h.alive and h not in w.creatures   # murió en la lava

def test_water():
    from world.terrain_factory import make_terrain_class
    water = TerrainType("Water", "~", 50, 0, {"walkable": False})
    Water = make_terrain_class(water)
    grass = TerrainType("Grass", ".", 100, 2)

    assert Water.__mro__[1].__name__ == "Blocking"          # el mixin quedó antes que Terrain
    w = World("t", [[Cell(Terrain(grass)), Cell(Water(water))]])
    h = make_species(fake_program())()

    assert not w.can_walk_at(1, 0)
    assert not w.place_creature(h, 1, 0)                    # no se coloca en el agua
    assert w.place_creature(h, 0, 0)
    assert not w.move_creature(h, 1, 0)                     # no se entra al agua


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print(f"OK   {t.__name__}")
    print(f"\n{len(tests)} pruebas pasaron")

