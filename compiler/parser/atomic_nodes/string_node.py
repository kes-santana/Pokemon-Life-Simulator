from compiler.parser.ast_node import ASTNode


class StringNode(ASTNode):
    def __init__(self, value: str):
        super().__init__()
        self.value= value

    def evaluate(self):
        return self.value