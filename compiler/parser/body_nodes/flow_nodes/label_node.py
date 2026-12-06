from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.parser_error import ParserError
from compiler.parser.scope import Scope
from compiler.parser.semantic_types import SemanticTypes


class LabelNode(ASTNode):
    def __init__(self, value, instruction_number: int, location: Location, scope: Scope):
        super().__init__(location)
        self.identifier = value
        self.instruction_number = instruction_number
        self.scope = scope
    
    def check_semantic(self):
        return {SemanticTypes.label_type}
    
    def check_scope(self):
        if self.scope.get_data(self.identifier, is_label=True) != None:
            error = ParserError()
            error.semantic_exception(self.location, f"el label {self.identifier} está definido más de una vez")
        else:
            self.scope.add_label(self.identifier, self.instruction_number)
    
    def evaluate(self):
        return