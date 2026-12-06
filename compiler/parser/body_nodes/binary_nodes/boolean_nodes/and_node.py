from compiler.parser.body_nodes.binary_nodes.binary_node import BinaryNode
from compiler.lexer.location import Location
from compiler.parser.scope import Scope
from compiler.parser.semantic_types import SemanticTypes


class AndNode(BinaryNode):
    def __init__(self, left, rigth, location: Location, scope: Scope):
        super().__init__(left, rigth, location, scope)
    
    def check_semantic(self):
        self.left.check_semantic()
        self.right.check_semantic()
        return {SemanticTypes.int_type}
    
    def check_scope(self):
        return super().check_scope()
    
    def evaluate(self):
        if self.left.evaluate() and self.right.evaluate():
            return 1
        else:
            return 0