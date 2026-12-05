from typing import Protocol, Sequence

class Executable(Protocol):
    """cualquier línea del cuerpo: Label, Goto, IfGoto, Assign, ActionCall."""
    line : int 
    def execute(self, ctx): ...

class ProgramLike(Protocol):
    """Lo que Creature necesita saber de una especie compilada."""
    name: str
    faction: str
    health: int
    vision: int
    lifespan: int
    statements: Sequence[Executable]
    labels: dict[str, int]