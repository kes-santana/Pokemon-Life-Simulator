from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope


class AsignNode(ASTNode):
    def __init__(self, identifier: str, value: ASTNode, location: Location, scope: Scope):
        super().__init__(location)
        self.identifier = identifier
        self.value = value
        self.scope = scope

    def check_semantic(self):
        value_type = self.value.check_semantic()
        self.scope.add_var_and_percep_type(self.identifier, set(value_type))    
    
    def check_scope(self):
        self.scope.add_var_and_percep_type(self.identifier, set())

    def evaluate(self): 
        self.scope.add_var_and_percep_value(self.identifier, self.value.evaluate())