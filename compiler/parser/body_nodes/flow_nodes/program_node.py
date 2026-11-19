from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope


class ProgramNode(ASTNode):
    def __init__(self, head_node: ASTNode, body_node: ASTNode, location: Location, scope: Scope):
        super().__init__(location)
        self.head_node = head_node
        self.body_node = body_node
        self.scope = scope
    
    def check_semantic(self):
        pass
    
    def check_scope(self):
        pass

    def evaluate(self):
        head= self.head_node.evaluate()
        body= self.body_node.evaluate()
        return head, body