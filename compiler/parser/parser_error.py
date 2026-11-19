from compiler.lexer.my_token import MyToken


class ParserError(Exception):
    """Error lanzado cuando el parser encuentra un token invalido dada la gramatica ya analizada."""

    def __init__(self, message: str = ""):
        super().__init__(message)
        self.message = message

    def raise_parser_exception(self, actual_token: MyToken, error_type) -> None: #todo ver como hacer lo del error type
        raise ParserError(f"Error: {error_type} '{actual_token.value}' [{actual_token.location}]")