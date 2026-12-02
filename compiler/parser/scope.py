from compiler.parser.instinct_method import InstinctMethod


class Scope:
    def __init__(self, parent: Scope | None):
        self.parent = parent
        self.variables_and_percep: dict[str, list[set, type]] = {}
        self.constants: dict[str, int] = {}
        self.methods: dict[str, InstinctMethod] = {}
        self.labels: dict[str, int] = {}
        self.jump = False
        self.jump_instruction = None

    def get_global_scope(self) -> Scope:
        if self.parent == None:
            return self
        return self.parent.get_global_scope()

    def get_data(self, identifier: str, is_const: bool=False, is_method: bool=False,
                    is_label: bool=False):
        data = self._define_data(is_const, is_method, is_label)
        value = data.get(identifier)
        if value:
            return value
        else: 
            if self.parent:
                return self.parent.get_data(identifier, is_const, is_method)
            else:
                return None
        
    def add_data(self, identifier: str, value: list[set, type]):
        is_saved = self.get_data(identifier)
        if not is_saved:
            self.variables_and_percep[identifier] = value
            return
        
        if self.variables_and_percep.__contains__(identifier):
            self.variables_and_percep[identifier][0].update(value[0])
            self.variables_and_percep[identifier][1] = value[1]
            return
        else:
            if self.parent:
                self.parent.add_data(identifier, value)
            # else: nunca se entra aqui
            #     self.data[identifier] = value

    def set_const(self, constants: dict[str, int]):
        self.constants = constants

    def set_const(self, methods: dict[str, int]):
        self.methods = methods

    def add_label(self, identifier: str, value: int):
        if self.parent == None:
            self.labels[identifier] = value
        else:
            self.parent.add_label(identifier, value)


    def _define_data(self, is_const: bool=False, is_method: bool=False, is_label: bool=False):
        data = self.constants if is_const else self.variables_and_percep
        data = self.methods if is_method else data
        data = self.labels if is_label else data
        return data

    # def _save(self, identifier: str, value, is_add_type: bool):
    #     # agregar un nuevo tipo al set
    #     is_saved = self.get_data(identifier)

    #     if is_add_type:
    #         if is_saved:
    #             if self.data[identifier][0]:
    #                 self.data[identifier][0].append(value)
    #         else: 
    #             self.data[identifier]
    #             self.data[identifier][0] = {value}
    #     # actualizar el valor de la variable
    #     else:
    #         self.data[identifier][1] = value
      