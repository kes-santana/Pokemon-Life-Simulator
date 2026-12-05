from perceptions.perception import ReaderPerception


def _terrain_here(ctx):
    """El terreno bajo la criatura. Siempre existe: la criatura está dentro del mapa."""
    c = ctx.creature
    return ctx.world.cell_at(c.x, c.y).terrain


SELF_PERCEPTIONS = [
    ReaderPerception("health",       lambda ctx: ctx.creature.health),
    ReaderPerception("age",          lambda ctx: ctx.creature.age),
    ReaderPerception("lifespan",     lambda ctx: ctx.creature.lifespan),
    ReaderPerception("vision",       lambda ctx: ctx.creature.vision),
    ReaderPerception("species",      lambda ctx: ctx.creature.species_name),   # texto
    ReaderPerception("faction",      lambda ctx: ctx.creature.faction),        # texto
    ReaderPerception("x",            lambda ctx: ctx.creature.x),
    ReaderPerception("y",            lambda ctx: ctx.creature.y),
    ReaderPerception("terrain_here", lambda ctx: _terrain_here(ctx).name),     # texto
    ReaderPerception("reserve_here", lambda ctx: _terrain_here(ctx).reserve),
]