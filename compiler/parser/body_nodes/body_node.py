from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.body_nodes.flow_nodes.action_node import ActionNode
from compiler.parser.scope import Scope

class BodyNode(ASTNode):
    def __init__(self, instructions: list[ASTNode], location: Location, scope: Scope):
        super().__init__(location)
        self.instructions = instructions
        self.scope = scope
    
    def check_semantic(self):
        for i in self.instructions:
            i.check_semantic()
    
    def check_scope(self):
        for i in self.instructions:
            i.check_scope()
    
    def evaluate(self):
        for i in self.instructions:
            global_scope = self.scope.get_global_scope()
            if global_scope is self:
                if self.scope.jump:
                    self.scope.jump = False
                    i = self.scope.jump_instruction
            
            i.evaluate()
            if type(i) == ActionNode and i.identifier != "say":
                global_scope.jump = True
                global_scope.jump_instruction = i + 1
                return
            
            # label1
            # code...
            # action
            # goto label1
            # if 1 {
            # action
            # goto label1
            # }