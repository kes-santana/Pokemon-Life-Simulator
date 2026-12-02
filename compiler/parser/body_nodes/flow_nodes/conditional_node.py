
from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope


class ConditionalNode(ASTNode):
    def __init__(self, condition: ASTNode, body: ASTNode, location: Location, scope: Scope):
        super().__init__(location)
        self.condition = condition
        self.body = body
        self.scope = scope
    
    def check_semantic(self):
        self.condition.check_semantic()
        self.body.check_semantic()
    
    def check_scope(self):
        self.condition.check_scope()
        self.body.check_scope()
    
    def evaluate(self):
        if self.condition.evaluate():
            self.body.evaluate()