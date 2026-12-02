from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope
from compiler.parser.semantic_types import SemanticTypes


class ConstantNode(ASTNode):
    def __init__(self, value: str, location: Location, scope: Scope):
        super().__init__(location)
        self.value = value
        self.scope = scope

    def check_semantic(self):
        return {SemanticTypes.int_type}
    
    def check_scope(self):
        return super().check_scope()
    
    def evaluate(self):
        return self.scope.get_data(self.value, is_const=True)