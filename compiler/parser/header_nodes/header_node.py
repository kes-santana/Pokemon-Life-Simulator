from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope

class HeaderNode(ASTNode):
    def __init__(self, instructions: list[ASTNode], location: Location, scope: Scope):
        super().__init__(location)
        self.instructions = instructions
        self.scope = scope
        
    def check_semantic(self):
        pass
    
    def check_scope(self):
        pass

    def evaluate(self):
        for i in self.instructions:
            i.evaluate()