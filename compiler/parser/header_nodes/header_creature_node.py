from compiler.parser.ast_node import ASTNode

class HeaderCreatureNode(ASTNode):
    def __init__(self, value):
        super().__init__()
        self.value = value
    
    def evaluate(self):
        #TODO: Llenar alguna especie de context o ambito
        return super().evaluate()