from compiler.parser.ast_node import ASTNode

class HeaderNode(ASTNode):
    def __init__(self, instructions: list[ASTNode]):
        super().__init__()
        self.instructions = instructions
    
    def evaluate(self):
        for i in self.instructions:
            i.evaluate()