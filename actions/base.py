from abc import ABC, abstractmethod
from shared.errors import InstinctRuntimeError


class Action(ABC):
    name: str = ""
    arity: int = 0
    consumes_turn: bool = True

    def __init__(self, line: int | None = None):
        self.line = line

    def _require_int(self, value, arg_name: str) -> int:
        if type(value) is not int:
            raise InstinctRuntimeError(
                f"'{arg_name}' en {self.name} debe ser un número entero",
                self.line,
            )
        return value

    def _require_dir(self, value, arg_name: str) -> int:
        num = self._require_int(value, arg_name)
        if num not in (-1, 0, 1):
            raise InstinctRuntimeError(
                f"'{arg_name}' en {self.name} debe estar en {{-1, 0, 1}}, recibido {num}",
                self.line,
            )
        return num

    @abstractmethod
    def apply(self, creature, sim) -> None:
        """aplica el efecto de la acción sobre la criatura o la simulación."""