# main_console.py
# python main_console.py --map "Plain with rocks" --place Hobbit:8,Uruk:3 --ticks 300 --seed 42
import argparse, os, random, sys, time, subprocess
from pathlib import Path

from simulation.resources import load_resources
from simulation.catalog_builder import build_catalog
from simulation.simulation import Simulation
from loaders.map_loader import load_map

# --- compilador: cambia SOLO esta parte cuando tu compañero termine el suyo ---
from dev_programs import fake_compile as compile_fn
# from functools import partial
# from language.compiler import compile_source
# compile_fn = partial(compile_source, catalog=build_catalog())
# ------------------------------------------------------------------------------


def clear():
    print("\033[H\033[2J", end="", flush=True)

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data", help="carpeta con terrains/ objects/ maps/ creatures/")
    p.add_argument("--map", default=None, help="nombre del mapa (por defecto, el primero)")
    p.add_argument("--place", default="Hobbit:6,Uruk:3", help="Especie:cantidad,Especie:cantidad")
    p.add_argument("--ticks", type=int, default=200)
    p.add_argument("--delay", type=float, default=0.1, help="segundos entre ticks (0 = sin pausa)")
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--quiet", action="store_true", help="solo imprime el resumen final")
    return p.parse_args()


def place_randomly(world, resources, spec, rng):
    free = [(x, y) for y in range(world.height) for x in range(world.width)
            if world.cell_at(x, y).can_walk()]
    rng.shuffle(free)
    for part in spec.split(","):
        name, count = part.split(":")
        if name not in resources.creatures.species:
            print(f"[aviso] especie desconocida: {name}")
            continue
        for _ in range(int(count)):
            if not free:
                return
            x, y = free.pop()
            world.place_creature(resources.creatures.spawn(name), x, y)


def population(world):
    counts = {}
    for c in world.creatures:
        counts[c.species_name] = counts.get(c.species_name, 0) + 1
    return counts


def main():
    args = parse_args()
    resources = load_resources(Path(args.data), compile_fn)
    for e in resources.errors:
        print("[ERROR de carga]", e)
    if not resources.maps:
        sys.exit("No hay mapas válidos.")
    if not resources.creatures.species:
        sys.exit("No hay criaturas cargadas (¿existen creatures/hobbit.ins y uruk.ins?).")

    map_name = args.map or next(iter(resources.maps))
    if map_name not in resources.maps:
        sys.exit(f"Mapa desconocido. Disponibles: {list(resources.maps)}")
    world = load_map(resources.maps[map_name], resources.tiles)

    seed = args.seed if args.seed is not None else random.randrange(2**32)
    place_randomly(world, resources, args.place, random.Random(seed))   # colocación repetible
    sim = Simulation(world, build_catalog(), seed=seed)
    print(f"Mapa: {map_name} | semilla: {seed} | criaturas: {population(world)}")
    time.sleep(1)

    for _ in range(args.ticks):
        if not args.quiet:
            clear()
            print(world.render())
            print(f"\ntick {sim.tick} | semilla {seed} | {population(world)}")
            print("\n".join(sim.logs[-6:]))
            if args.delay:
                time.sleep(args.delay)
        sim.step()
        if sim.extinct:
            break

    print(f"\nFIN en el tick {sim.tick} | semilla {seed} | población: {population(world)}")
    errors = [m for m in sim.logs if "muere:" in m]
    print(f"errores de ejecución: {len(errors)}")
    for m in errors[:5]:
        print("  ", m)


if __name__ == "__main__":
    main()