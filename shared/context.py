# Obj: crear una interfaz CONTEXT que no importe nada y q el AST y el world la importen, el ast para saber cosas sobre el mundo como see, name y
# el mundo para ejecutar el ast 

from abc import ABC, abstractmethod
from typing import Protocol

Value = int | str


class ActionLike(Protocol):
    """es lo que devuelve make_action, es decir una accion ya lista para ejecutar"""
    consumes_turn: bool


class Context(ABC):
    """todo lo que el AST puede preguntar o pedir durante un turno."""

    @abstractmethod
    def lookup(self, name: str, line: int) -> Value:
        """valor de un nombre se resuelve en este orden:
        constante, percepción, variable propia y lanza InstinctRuntimeError
        si es una variable que nunca se asignó."""

    @abstractmethod
    def assign(self, name: str, value: Value, line: int) -> None:
        """guarda (o actualiza) una variable propia de la criatura.
        persiste entre turnos. lanza InstinctRuntimeError si el nombre es
        de solo lectura (percepción o constante)."""

    @abstractmethod
    def call(self, name: str, args: list[Value], line: int) -> Value:
        """ejecuta una función reservada (see, name y las extensiones)
        con los argumentos ya evaluados y devuelve su valor."""

    @abstractmethod
    def jump(self, label: str) -> None:
        """cambia el punto de ejecución a una etiqueta (goto, if ... goto).
        el compilador ya garantizó que la etiqueta existe."""

    @abstractmethod
    def make_action(self, name: str, args: list[Value], line: int) -> ActionLike:
        """construye la acción `name` con los argumentos ya evaluados.
        ojo noo la aplica: la devuelve para que el simulador la ejecute.
        la propia acción valida sus argumentos (números, dx/dy en
        {-1, 0, 1}...) y lanza InstinctRuntimeError si son inválidos."""