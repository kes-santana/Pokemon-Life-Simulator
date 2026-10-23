from compiler.parser.ast_node import ASTNode


class ProgramNode(ASTNode):
    def __init__(self, head_node: ASTNode, body_node: ASTNode):
        super().__init__()
        self.head_node = head_node
        self.body_node = body_node
    
    def evaluate(self):
        head= self.head_node.evaluate()
        body= self.body_node.evaluate()
        return head, body