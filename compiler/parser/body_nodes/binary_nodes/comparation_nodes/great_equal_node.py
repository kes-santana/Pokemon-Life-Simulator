from compiler.lexer.location import Location
from compiler.parser.body_nodes.binary_nodes.binary_node import BinaryNode
from compiler.parser.scope import Scope


class GreatEqualNode(BinaryNode):
    def __init__(self, left, rigth, location: Location, scope: Scope):
        super().__init__(left, rigth, location, scope)
    
    def check_semantic(self):
        return super().check_semantic()
    
    def check_scope(self):
        return super().check_scope()
    
    def evaluate(self):
        return self.left.evaluate() >= self.right.evaluate()