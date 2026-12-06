from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.parser_error import ParserError
from compiler.parser.scope import Scope

class IdentifierNode(ASTNode):
    def __init__(self, identifier: str, location: Location, scope: Scope):
        super().__init__(location)
        self.identifier = identifier
        self.scope = scope

    def check_semantic(self):
        return self.scope.get_data(self.identifier)

    def check_scope(self):
        variable = self.scope.get_data(self.identifier)
        if variable == None:
            error = ParserError()
            error.semantic_exception(self.location, f"el identificador '{variable}' no está definido")
        
    def evaluate(self):
        return self.scope.get_data(self.identifier, is_var_value=True)