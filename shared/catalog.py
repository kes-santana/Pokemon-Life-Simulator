# esto es un registro donde yo registro acciones, funciones, percepciones, y contsantes 
# el compilador consultaria exixste move? cuantos argumentos ? y yo lo lleno 

from typing import Any

RESERVED_WORDS = {"if", "goto", "and", "or", "not"}


class Catalog:
    """registro de los nombres del lenguaje Instinct: acciones, funciones,
    percepciones y constantes.
    ojo q ampliar el lenguaje = registrar una clase más, sin tocar nada existente."""

    def __init__(self) -> None:
        self._actions: dict[str, Any] = {}        
        self._functions: dict[str, Any] = {}      
        self._perceptions: dict[str, Any] = {}    
        self._constants: dict[str, int] = {}      
    
    # registro (lo llama build_catalog)

    def register_action(self, action_cls) -> None:
        self._claim(action_cls.name)
        self._actions[action_cls.name] = action_cls

    def register_function(self, function) -> None:
        self._claim(function.name)
        self._functions[function.name] = function

    def register_perception(self, perception) -> None:
        self._claim(perception.name)
        self._perceptions[perception.name] = perception

    def register_constant(self, name: str, value: int) -> None:
        self._claim(name)
        self._constants[name] = value

    def _claim(self, name: str) -> None:
        """un nombre solo puede significar una cosa en todo el lenguaje."""
        if name in RESERVED_WORDS:
            raise ValueError(f"'{name}' es una palabra reservada")
        if self.is_known(name):
            raise ValueError(f"el nombre '{name}' ya está registrado")

    # consultas del compilador

    def has_action(self, name: str) -> bool:
        return name in self._actions

    def action_arity(self, name: str) -> int:
        return self._actions[name].arity

    def has_function(self, name: str) -> bool:
        return name in self._functions

    def function_arity(self, name: str) -> int:
        return self._functions[name].arity

    def has_perception(self, name: str) -> bool:
        return name in self._perceptions

    def has_constant(self, name: str) -> bool:
        return name in self._constants

    def is_readonly(self, name: str) -> bool:
        """percepciones y constantes: no se les puede asignar."""
        return name in self._perceptions or name in self._constants

    def is_known(self, name: str) -> bool:
        return (name in self._actions or name in self._functions
                or name in self._perceptions or name in self._constants)

    # consultas del simulador (TurnContext)

    def get_action(self, name: str):
        return self._actions[name]

    def get_function(self, name: str):
        return self._functions[name]

    def get_perception(self, name: str):
        return self._perceptions[name]

    def get_constant(self, name: str) -> int:
        return self._constants[name]

    # listados (para depurar o mostrar en la ui)

    def action_names(self) -> list[str]:
        return sorted(self._actions)

    def perception_names(self) -> list[str]:
        return sorted(self._perceptions)