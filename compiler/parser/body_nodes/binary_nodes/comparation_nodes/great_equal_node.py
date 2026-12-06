from compiler.lexer.location import Location
from compiler.parser.body_nodes.binary_nodes.binary_node import BinaryNode
from compiler.parser.parser_error import ParserError
from compiler.parser.scope import Scope
from compiler.parser.semantic_types import SemanticTypes


class GreatEqualNode(BinaryNode):
    def __init__(self, left, rigth, location: Location, scope: Scope):
        super().__init__(left, rigth, location, scope)
    
    def check_semantic(self):
        if self.left.check_semantic().intersection(self.right.check_semantic()):
            return {SemanticTypes.int_type}
        else: 
            error = ParserError()
            error.semantic_diferent_types_exception(self.location)
    
    def check_scope(self):
        return super().check_scope()
    
    def evaluate(self):
        left = self.left.evaluate()
        right = self.right.evaluate()
        if type(left) == type(right):
            if type(left) != str:
                if left >= right:
                    return 1
                else:
                    return 0
            else:
                error = ParserError()
                error.semantic_str_operation_exception(self.location, ">=")
        else:
            error = ParserError()
            error.semantic_diferent_types_exception(self.location)