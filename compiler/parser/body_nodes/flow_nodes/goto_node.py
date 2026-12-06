from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.parser_error import ParserError
from compiler.parser.scope import Scope
from compiler.parser.semantic_types import SemanticTypes


class GoToNode(ASTNode):
    def __init__(self, identifier: str, location: Location, scope: Scope):
        super().__init__(location)
        self.identifier = identifier
        self.scope = scope

    def check_semantic(self):
        return {SemanticTypes.none_type}
    
    def check_scope(self):
        if self.scope.get_data(self.identifier, is_label=True) == None:
            error = ParserError()
            error.semantic_exception(self.location, f"el label {self.identifier} no está definido")
        
    def evaluate(self):
        self.scope.set_jump_available(self.identifier)



        # global_scope = self.scope.get_global_scope()
        # global_scope.jump = True
        # jump_instruction = self.scope.get_data(self.identifier, is_label=True)
        # global_scope.jump_instruction = jump_instruction
        # return

        