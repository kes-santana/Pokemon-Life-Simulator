


from compiler.lexer.my_token import MyToken


class LexerError(Exception):
    """Error lanzado cuando el lexer encuentra un caracter o token invalido."""

    def __init__(self, message: str = ""):
        super().__init__(message)
        self.message = message

    def raise_lexer_exception(self, last_token: MyToken | None, word: str, line: int, column: int) -> None:
        anterior = f"despues de {last_token.value}" if last_token is not None else ""
        raise LexerError(f"Lexer error: caracter no valido '{word}' {anterior} is found at [{line}, {column}]")
