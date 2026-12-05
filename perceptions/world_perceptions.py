from perceptions.perception import ReaderPerception


def _others(ctx):
    """Criaturas vivas del mapa, sin contar a la que pregunta."""
    me = ctx.creature
    return [c for c in ctx.world.creatures if c is not me and c.alive]


WORLD_PERCEPTIONS = [
    ReaderPerception("width",  lambda ctx: ctx.world.width),
    ReaderPerception("height", lambda ctx: ctx.world.height),
    ReaderPerception("tick",   lambda ctx: ctx.sim.tick),
    ReaderPerception("total_creatures", lambda ctx: len(_others(ctx))),
    ReaderPerception("total_allies",
                     lambda ctx: sum(1 for c in _others(ctx) if ctx.creature.is_ally_of(c))),
    ReaderPerception("total_enemies",
                     lambda ctx: sum(1 for c in _others(ctx) if not ctx.creature.is_ally_of(c))),
    # única fuente de azar del lenguaje: se evalúa en cada lectura, sin caché,
    # y sale del rng con semilla de Simulation (así la simulación es repetible)
    ReaderPerception("random", lambda ctx: ctx.sim.rng.randrange(100)),
]