from compiler.parser.instinct_method import InstinctMethod
from compiler.parser.semantic_types import SemanticTypes


class Scope:
    def __init__(self, parent: Scope | None):
        self.parent = parent
        self.var_and_percep_types: dict[str, set[SemanticTypes]] = {}
        self.var_and_percep_values: dict[str, type] = {}
        self.constants: dict[str, int] = {}
        self.methods: dict[str, InstinctMethod] = {}
        self.labels: dict[str, int] = {}
        self.jump = False
        self.jump_instruction = None
        self.action_break = False

    def get_global_scope(self) -> Scope:
        if self.parent == None:
            return self
        return self.parent.get_global_scope()

    def get_data(self, identifier: str, is_var_value: bool=False, is_const: bool=False,
                    is_method: bool=False, is_label: bool=False):
        data = self._define_data(is_var_value, is_const, is_method, is_label)
        value = data.get(identifier)
        if value:
            return value
        else: 
            if self.parent:
                return self.parent.get_data(identifier, is_const, is_method)
            else:
                return None
        
        # TODO ver como fusionar este metodo y el de abajo
    def add_var_and_percep_type(self, identifier: str, value: set):
        is_saved = self.get_data(identifier)
        if not is_saved:
            self.var_and_percep_types[identifier] = value
            return
        
        if self.var_and_percep_types.__contains__(identifier):
            self.var_and_percep_types[identifier].update(value)
            return
        else:
            if self.parent:
                self.parent.add_var_and_percep_type(identifier, value)

    def add_var_and_percep_value(self, identifier: str, value: set):
        is_saved = self.get_data(identifier, is_var_value=True)
        if is_saved == None:
            self.var_and_percep_values[identifier] = value
            return
        
        if self.var_and_percep_values.__contains__(identifier):
            self.var_and_percep_values[identifier] = value
            return
        else:
            if self.parent:
                self.parent.add_var_and_percep_value(identifier, value)

    def set_const(self, constants: dict[str, int]):
        self.constants = constants

    def set_const(self, methods: dict[str, int]):
        self.methods = methods

    def add_label(self, identifier: str, value: int):
        self.labels[identifier] = value

    def _define_data(self, is_var_value: bool=False, is_const: bool=False,
                    is_method: bool=False, is_label: bool=False):
        data = self.var_and_percep_values if is_var_value else self.var_and_percep_types
        data = self.constants if is_const else data
        data = self.methods if is_method else data
        data = self.labels if is_label else data
        return data

    def set_jump_available(self, label: str):
        self.jump = True
        if self.labels.__contains__(label):
            self.jump_instruction = self.labels[label]
        else:
            self.parent.set_jump_available(label)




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
      