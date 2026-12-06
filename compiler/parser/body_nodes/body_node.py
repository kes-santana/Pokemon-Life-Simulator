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
        i = 0 #self.scope.jump_instruction if self.scope.jump_instruction != None else 0
        while i < self.instructions: # todo agregar al final de cada body un end_bodyNode para evitar q el action sea la ultima innstruc y que el goto no se modifique
            if self.scope.jump:
                self.scope.jump = False
                if self.scope.jump_instruction == None:
                    return
                else:
                    i = self.scope.jump_instruction
                    self.scope.jump_instruction = None
                    continue
            
            self.instructions[i].evaluate()
            if self.scope.action_break:
                self.scope.action_break = False
                self.scope.jump_instruction = i + 1 # el jump se setea desde el actionNode
                return
            i += 1
            
        # for i in self.instructions:
        #     global_scope = self.scope.get_global_scope()
        #     if global_scope is self:
        #         if self.scope.jump:
        #             self.scope.jump = False
        #             i = self.scope.jump_instruction
            
        #     i.evaluate()
        #     if type(i) == ActionNode and i.identifier != "say":
        #         global_scope.jump = True
        #         global_scope.jump_instruction = i + 1
        #         return
            
            # label1
            # code...
            # action
            # goto label1
            # if 1 {
            # action
            # goto label1
            # }