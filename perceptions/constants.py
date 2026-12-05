NONE = -1     # fuera del radio de visión: no se sabe qué hay
GROUND = 0    # solo terreno, se puede pisar
OBJECT = 1    # objeto (o fuera del mapa pero dentro del radio: el borde es un muro)
ALLY = 2      # criatura de la misma facción (la propia casilla devuelve ALLY)
ENEMY = 3     # criatura de otra facción

# Lo que lee build_catalog: nombre en el lenguaje -> valor
CONSTANTS: dict[str, int] = {
    "NONE": NONE,
    "GROUND": GROUND,
    "OBJECT": OBJECT,
    "ALLY": ALLY,
    "ENEMY": ENEMY,
}