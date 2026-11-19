from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope


class FunctionNode(ASTNode):
    def __init__(self, identifier: str, params: list[ASTNode], location: Location, scope: Scope):
        super().__init__(location)
        self.identifier = identifier
        self.params = params
        self.scope = scope

    def check_semantic(self):
        pass
    def check_scope(self):
        pass
    def evaluate(self):
        pass