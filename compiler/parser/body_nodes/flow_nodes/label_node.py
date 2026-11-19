from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope


class LabelNode(ASTNode):
    def __init__(self, value, location: Location, scope: Scope):
        super().__init__(location)
        self.value = value
        self.line = location.line
        self.scope = scope
    
    def check_semantic(self):
        pass
    
    def check_scope(self):
        pass
    
    def evaluate(self):
        pass