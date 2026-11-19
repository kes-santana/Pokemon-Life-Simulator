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
        pass
    
    def check_scope(self):
        pass
    
    def evaluate(self):
        pass