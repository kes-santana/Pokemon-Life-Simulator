from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope


class ActionNode(ASTNode):
    def __init__(self, identifier: str, params: list[ASTNode], location: Location, scope: Scope):
        super().__init__(location)
        self.identifier = identifier
        self.params = params
        self.scope = scope
    
    def check_semantic(self):
        return super().check_semantic()
    
    def check_scope(self):
        return super().check_scope()
     
    def evaluate(self): #TODO: ver si hay que agregar algo
        # zip()
        return super().evaluate()