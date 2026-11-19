from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope

class HeaderLifespanNode(ASTNode):
    def __init__(self, value, location: Location, scope: Scope):
        super().__init__(location)
        self.value = value
        self.scope = scope
    
    def check_semantic(self):
        pass
    
    def check_scope(self):
        pass
    
    def evaluate(self):
        #TODO: Llenar alguna especie de context o ambito
        return super().evaluate()