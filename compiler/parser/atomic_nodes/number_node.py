from compiler.parser.ast_node import ASTNode


class NumberNode(ASTNode):
    def __init__(self, value: int):
        super().__init__()
        self.value = value
        
    def evaluate(self):
        return self.value