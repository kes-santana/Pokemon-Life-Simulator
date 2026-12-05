from abc import ABC, abstractmethod


class Entity(ABC):
    """es todo lo que ocupa una casilla y tiene una reserva que se puede
    quitar a golpes: Terreno, Objeto y Criatura.
    es abstracta: no se puede crear una Entity directamente, solo sus hijas.
    """

    def __init__(self, name: str, char: str, reserve: int):
        self.name = name        # lo que devuelve name(x, y) en el lenguaje
        self.char = char        # carácter para dibujar en consola
        self.reserve = reserve  # la reserva o la vida 

    # lo que es igual para los tres

    def receive_hit(self, amount: int) -> None:
        """Lo llaman attack y consume. Resta y avisa si se agotó."""
        self.reserve -= amount
        if self.is_empty():
            self.on_depleted()

    def gain(self, amount: int) -> None:
        """Lo usa consume (el 'heal'). No hay tope, como dice el enunciado."""
        self.reserve += amount

    def is_empty(self) -> bool:
        return self.reserve <= 0

    def is_dead(self) -> bool:
        """Solo las criaturas pueden 'morir'. Por defecto, no."""
        return False

    # lo que cada clase hija decide a su manera 

    @abstractmethod
    def on_depleted(self) -> None:
        """Qué pasa al llegar a 0. SOLO cambia el estado de la propia entidad."""

    @abstractmethod
    def can_walk(self) -> bool:
        """True si move() puede pisar esta casilla."""

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.name!r}, reserva={self.reserve})"
