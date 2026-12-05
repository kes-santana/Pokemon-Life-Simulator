from world.creature import Creature
from shared.program import ProgramLike
from typing import Callable 

# esto seria un diccionario para registrar rasgos de criaturas, 
# que luego se inyectan en la clase generada por make_species
# quedaria agregar aqui los rasgos/funciones q queramos poner 
TRAIT_REGISTRY : dict[str, dict[str, Callable]] = {} 

def make_species(program: ProgramLike) -> type[Creature]:
    """genera la clase de una especie de criatura a partir de su programa AST. """
    class_attrs = {
        "_program": program,
        "species_name": program.name,
        "faction": program.faction,
        "vision": program.vision,
        "lifespan": program.lifespan,
        "_initial_health": program.health,
        "char": program.name[0].upper(),
    }

   #si el nombre de la especie tiene comportamientos registrados, los inyecto
    specie_name = program.name.lower()
    if specie_name in TRAIT_REGISTRY:
        class_attrs.update(TRAIT_REGISTRY[specie_name]) # agrgamos los rasgos de la especie

    # se crea la clase
    return type(program.name, (Creature,), class_attrs)