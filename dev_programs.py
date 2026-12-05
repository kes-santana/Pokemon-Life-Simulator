# dev_programs.py  -- PROVISIONAL: se borra cuando exista el compilador real
from types import SimpleNamespace as NS
from shared.errors import InstinctCompileError
from perceptions.constants import GROUND


class Label:
    def __init__(self, name): self.name = name
    def execute(self, ctx): return None

class Goto:
    def __init__(self, label): self.label = label
    def execute(self, ctx): ctx.jump(self.label); return None

class If:
    def __init__(self, cond, label): self.cond, self.label = cond, label
    def execute(self, ctx):
        if self.cond(ctx): ctx.jump(self.label)
        return None

class Call:
    def __init__(self, name, *args, line=1):
        self.name, self.args, self.line = name, args, line
    def execute(self, ctx):
        vals = [a(ctx) if callable(a) else a for a in self.args]
        return ctx.make_action(self.name, vals, self.line)


def v(name):                       # percepción como argumento: v("enemy_dx")
    return lambda ctx: ctx.lookup(name, 1)

def neg(name):
    return lambda ctx: -ctx.lookup(name, 1)

def L(ctx, name):
    return ctx.lookup(name, 1)


def build(header, items):
    """items: strings = etiquetas; nodos = líneas. Calcula labels como el compilador."""
    statements, labels = [], {}
    for it in items:
        if isinstance(it, str):
            labels[it] = len(statements)
            statements.append(Label(it))
        else:
            statements.append(it)
    return NS(**header, statements=statements, labels=labels)


def hobbit():
    free = lambda dx: (lambda c: c.call("see", [L(c, "x") + dx, L(c, "y")], 1) == GROUND)
    return build(dict(name="Hobbit", faction="shire", health=60, vision=5, lifespan=300), [
        "start",
        If(lambda c: L(c, "enemy_dist") >= 0, "flee"),
        If(lambda c: L(c, "health") > 45 and L(c, "total_allies") < 20, "breed"),
        If(lambda c: L(c, "reserve_here") > 0 and L(c, "health") < 80, "eat"),
        If(lambda c: L(c, "ally_dist") > 1, "go_ally"),
        Call("wait", 1), Goto("start"),
        "flee", Call("say", "they are taking us to Isengard"),
        Call("move", neg("enemy_dx"), neg("enemy_dy"), 2), Goto("start"),
        "eat", Call("consume", 0, 0, 10, 10), Goto("start"),
        "go_ally", Call("move", v("ally_dx"), v("ally_dy"), 1), Goto("start"),
        "breed",
        If(free(1), "right"), If(free(-1), "left"),
        Call("wait", 1), Goto("start"),
        "right", Call("reproduce", 1, 0, 20), Goto("start"),
        "left", Call("reproduce", -1, 0, 20), Goto("start"),
    ])


def uruk():
    rnd = lambda c: L(c, "random") % 3 - 1
    return build(dict(name="Uruk", faction="isengard", health=80, vision=6, lifespan=400), [
        "start",
        If(lambda c: L(c, "health") < 20, "flee"),
        If(lambda c: L(c, "enemy_dist") == 1, "bite"),
        If(lambda c: L(c, "enemy_dist") > 0, "hunt"),
        "wander", Call("move", rnd, rnd, 1), Goto("start"),
        "bite", Call("consume", v("enemy_dx"), v("enemy_dy"), 15, 15), Goto("start"),
        "hunt", Call("move", v("enemy_dx"), v("enemy_dy"), 2), Goto("start"),
        "flee", Call("move", neg("enemy_dx"), neg("enemy_dy"), 3), Goto("start"),
    ])


PROGRAMS = {"hobbit": hobbit, "uruk": uruk}      # nombre de archivo .ins -> Program


def fake_compile(path):
    """Misma forma que CompileFn: recibe un Path y devuelve un Program."""
    try:
        return PROGRAMS[path.stem]()
    except KeyError:
        raise InstinctCompileError("sin programa provisional para este .ins", 1)