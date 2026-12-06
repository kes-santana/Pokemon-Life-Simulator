from compiler.lexer.location import Location
from compiler.parser.ast_node import ASTNode
from compiler.parser.instinct_method import InstinctMethod
from compiler.parser.parser_error import ParserError
from compiler.parser.scope import Scope
from context import Context


class FunctionNode(ASTNode):
    def __init__(self, identifier: str, params: list[ASTNode], location: Location, scope: Scope):
        super().__init__(location)
        self.identifier = identifier
        self.params = params
        self.scope = scope

    def check_semantic(self):
        function: InstinctMethod = self.scope.get_data(self.identifier, is_method=True)
        if function.count_of_params == len(self.params):
            for param in self.params:
                param.check_semantic()
            return self.scope.get_data(self.identifier, is_method=True).return_type
        else:
            error = ParserError()
            error.semantic_exception(self.location, f"la función {self.identifier} debe recibir \
                        {function.count_of_params} pero solo se le han pasado {len(self.params)}")
    
    def check_scope(self):
        function: InstinctMethod = self.scope.get_data(self.identifier, is_method=True)
        if not function:
            error = ParserError()
            error.semantic_exception(self.location, f"la función {self.identifier} no está definida")
        
        for param in self.params:
            param.check_scope()


    def evaluate(self, creature_id: int):
        func_params = []
        for param in self.params:
            func_params.append(param.evaluate())
        context = Context()
        context.methods[self.identifier](creature_id, func_params)