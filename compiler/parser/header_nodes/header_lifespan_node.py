from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope
from compiler.parser.semantic_types import SemanticTypes

class HeaderLifespanNode(ASTNode):
    def __init__(self, value, location: Location, scope: Scope):
        super().__init__(location)
        self.value = value
        self.scope = scope
        
    def check_semantic(self):
        self.scope.add_data("lifespan", [set(SemanticTypes.int_type), None])    
    
    def check_scope(self):
        self.scope.add_data("lifespan", [set(), None])
    
    def evaluate(self):
        self.scope.add_data("lifespan", [set(), int(self.value)])