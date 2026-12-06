from compiler.lexer.location import Location
from compiler.lexer.my_token import MyToken
from compiler.parser.semantic_types import SemanticTypes


class ParserError(Exception):
    """Error lanzado cuando el parser encuentra un token inválido dada la gramática ya analizada."""

    def __init__(self, message: str = ""):
        super().__init__(message)
        self.message = message

    def sintax_exception(self, actual_token: MyToken, expected: str) -> None:
        raise ParserError(f"Syntax error: Expected '{expected}' but '{actual_token.value}' \
                        (type: {actual_token.token_type.value}) is found \
                        at [{actual_token.location}]")
    
    def header_sintax_exception(self, location: Location, expected: str) -> None:
        raise ParserError(f"Syntax error: {expected} at [{location}]")
    
    # TODO : crear clases syntax y semantic excep
    
    def semantic_exception(self, location: Location, expected: str) -> None:
            raise ParserError(f"Semantic error: {expected} at [{location}]")
    
    def semantic_diferent_types_exception(self, location: Location) -> None:
        raise ParserError(f"Semantic error: no se puede realizar operaciones aritméticas o de \
                    comparación entre valores de distinto tipo at [{location}]")
    
    def semantic_str_operation_exception(self, location: Location, operation) -> None:
        raise ParserError(f"Semantic error: no se puede realizar la operación {operation} \
                    entre valores de tipo ({SemanticTypes.str_type}) at [{location}]")
    