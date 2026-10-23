from abc import ABC
from compiler.parser.ast_node import ASTNode


class BinaryNode(ABC, ASTNode):
    def __init__(self, left: ASTNode, rigth: ASTNode):
        super().__init__()
        self.left = left
        self.right = rigth