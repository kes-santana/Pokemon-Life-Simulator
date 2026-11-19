from compiler.lexer.token_type import TokenType
from compiler.lexer.location import Location


class MyToken:
    def __init__(self, value: str, token_type: TokenType, location: Location):
        self.value = value
        self.token_type = token_type
        self.location = location