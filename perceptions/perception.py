from abc import ABC, abstractmethod
from typing import Callable


class Perception(ABC):
    """una variable de solo lectura del lenguaje (health, enemy_dist, random...) y 
    el simulador la 'rellena' al leerla: TurnContext.lookup llama a read(ctx)."""

    name: str    # nombre en el lenguaje Instinct

    @abstractmethod
    def read(self, ctx) -> int | str:
        """valor actual para la criatura de ctx (entero o texto)."""


class Function(ABC):
    """una función reservada del lenguaje (see, name y extensiones).
    se llama con argumentos ya evaluados."""

    name: str
    arity: int   # número de argumentos que espera

    @abstractmethod
    def call(self, ctx, args: list, line: int) -> int | str:
        """evalúa la función. lanza InstinctRuntimeError(msg, line) si
        los argumentos son inválidos"""


class ReaderPerception(Perception):
    """percepción definida por una simple función lectora.
    evita una clase por cada percepción simple"""

    def __init__(self, name: str, reader: Callable[[object], int | str]):
        self.name = name
        self._reader = reader

    def read(self, ctx) -> int | str:
        return self._reader(ctx)

    def __repr__(self) -> str:
        return f"ReaderPerception({self.name!r})"