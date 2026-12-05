from shared.catalog import Catalog

# acciones
from actions.wait import Wait
from actions.move import Move
from actions.attack import Attack
from actions.consume import Consume
from actions.reproduce import Reproduce
from actions.roar import Roar
from actions.say import Say

# funciones 
from perceptions.functions import See, Name
from perceptions.self_perceptions import SELF_PERCEPTIONS
from perceptions.world_perceptions import WORLD_PERCEPTIONS
from perceptions.nearby_perceptions import NEARBY_PERCEPTIONS

from perceptions.constants import CONSTANTS 

ACTIONS: list = [Wait, Move, Attack, Consume, Reproduce, Roar, Say,]

FUNCTIONS: list = [See(), Name()]

PERCEPTIONS: list = [*SELF_PERCEPTIONS, *WORLD_PERCEPTIONS, *NEARBY_PERCEPTIONS]


def build_catalog() -> Catalog:
    """crea el catálogo y lo llena. se llama una sola vez al arrancar;
    el resultado se le pasa al compilador y a la Simulation."""
    catalog = Catalog()
    for action in ACTIONS:
        catalog.register_action(action)          # se registra la CLASE
    for function in FUNCTIONS:
        catalog.register_function(function)      # se registra la INSTANCIA
    for perception in PERCEPTIONS:
        catalog.register_perception(perception)  # se registra la INSTANCIA
    for const_name, value in CONSTANTS.items():
        catalog.register_constant(const_name, value)
    return catalog