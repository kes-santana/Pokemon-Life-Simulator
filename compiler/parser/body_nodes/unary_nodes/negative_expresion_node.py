from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.parser_error import ParserError
from compiler.parser.scope import Scope
from compiler.parser.semantic_types import SemanticTypes

class NegativeExpressionNode(ASTNode):
    def __init__(self, value: ASTNode, location: Location, scope: Scope):
        super().__init__(location)
        self.value = value
        self.scope = scope

    def check_semantic(self):
        self.value.check_semantic()
        return {SemanticTypes.int_type}

    def check_scope(self):
        return self.value.check_scope()
    
    def evaluate(self):
        value = self.value.evaluate()
        if type(value) != str:
            return self.value.evaluate() * -1
        error = ParserError()
        error.semantic_str_operation_exception(self.location, "-")