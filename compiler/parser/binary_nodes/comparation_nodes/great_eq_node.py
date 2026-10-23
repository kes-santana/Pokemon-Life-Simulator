from compiler.parser.binary_nodes.binary_node import BinaryNode


class GreatEqualNode(BinaryNode):
    def __init__(self, left, rigth):
        super().__init__(left, rigth)
    
    def check_semantic(self):
        return super().check_semantic()
    
    def check_scope(self):
        return super().check_scope()
    
    def evaluate(self):
        return self.left.evaluate() >= self.right.evaluate()