from world.entity import Entity


class Creature(Entity):
# los rellena make_species (compartidos por toda la especie)
    _program = None        
    _initial_health = 1
    species_name = ""       
    faction = ""                
    vision = 1      
    lifespan = 1             
    char = "?"    

    def __init__(self, health: int | None = None):
        if self._program is None:
            raise TypeError("Usa una especie generada con make_species")

        start = self._initial_health if health is None else health
        super().__init__(self.species_name, self.char, start)

        # estado público
        self.x = 0
        self.y = 0
        self.age = 0
        self.alive = True

        # estado interno
        self._variables: dict[str, int | str] = {}
        self._pc = self._program.labels["start"]
        self._sleep_turns = 0

    @property
    def health(self) -> int:
        return self.reserve

    def is_ally_of(self, other: "Creature") -> bool:
        return self.faction == other.faction

    # implementación de lo abstracto de Entity 

    def on_depleted(self) -> None:
        self.alive = False

    def is_dead(self) -> bool:
        return not self.alive

    def can_walk(self) -> bool:
        return False

    # variables propias (memoria de la criatura)

    def has_variable(self, name: str) -> bool:
        return name in self._variables

    def get_variable(self, name: str) -> int | str:
        return self._variables[name]

    def set_variable(self, name: str, value: int | str) -> None:
        self._variables[name] = value

    # control de ejecución (el pc) 

    def fetch_statement(self):
        """esto devuelve la línea actual y deja el _pc apuntando a la siguiente.
        si ya no quedan líneas, vuelve a start: y devuelve None."""
        statements = self._program.statements
        if self._pc >= len(statements):
            self._pc = self._program.labels["start"]
            return None
        stmt = statements[self._pc]
        self._pc += 1
        return stmt

    def jump_to(self, label: str) -> None:
        self._pc = self._program.labels[label]

    # sueño por wait(n)

    def fall_asleep(self, turns: int) -> None:
        self._sleep_turns = max(0, turns - 1)

    def rest_one_turn(self) -> bool:
        if self._sleep_turns > 0:
            self._sleep_turns -= 1
            return True
        return False

    # reglas naturales (las aplica Simulation; la regla es de la criatura)

    def age_one_tick(self) -> None:
        self.reserve -= 1
        self.age += 1

    def should_die(self) -> bool:
        return self.is_empty() or self.age >= self.lifespan
