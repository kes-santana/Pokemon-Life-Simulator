from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope


class NumberNode(ASTNode):
    def __init__(self, value: int, location: Location, scope: Scope):
        super().__init__(location)
        self.value = value
        self.scope = scope
        
    def check_semantic(self):
        pass
    def check_scope(self):
        pass
    def evaluate(self):
        return self.value