from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope
from compiler.parser.semantic_types import SemanticTypes

class HeaderVisionNode(ASTNode):
    def __init__(self, value, location: Location,scope: Scope):
        super().__init__(location)
        self.value = value
        self.scope = scope

    def check_semantic(self):
        self.scope.add_var_and_percep_type("vision", set(SemanticTypes.int_type))    
    
    def check_scope(self):
        self.scope.add_var_and_percep_type("vision", set())

    def evaluate(self): 
        self.scope.add_var_and_percep_value("vision", int(self.value))