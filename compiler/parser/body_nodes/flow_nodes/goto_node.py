from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope

# TODO: revisar
class GoToNode(ASTNode):
    def __init__(self, identifier: str, location: Location, scope: Scope):
        super().__init__(location)
        self.identifier = identifier
        self.scope = scope

    def check_semantic(self):
        pass
    
    def check_scope(self):
        pass
    
    def evaluate(self):
        pass