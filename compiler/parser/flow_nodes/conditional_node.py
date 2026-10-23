
from compiler.parser.ast_node import ASTNode


class ConditionalNode(ASTNode):
    def __init__(self, condition: ASTNode, body: ASTNode):
        super().__init()
        self.condition = condition
        self.body = body
    
    def check_semantic(self):
        return super().check_semantic()
    
    def check_scope(self):
        return super().check_scope()
    
    def evaluate(self):
        if self.condition.evaluate():
            self.body.evaluate()