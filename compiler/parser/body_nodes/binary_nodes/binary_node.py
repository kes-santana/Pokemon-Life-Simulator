from abc import ABC
from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.scope import Scope


class BinaryNode(ASTNode, ABC):
    def __init__(self, left: ASTNode, right: ASTNode, location: Location, scope: Scope):
        super().__init__(location)
        self.left = left
        self.right = right
        self.scope = scope

    def check_scope(self):
        self.left.check_scope()
        self.right.check_scope()