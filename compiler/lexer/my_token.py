from token_type import TokenType


class MyToken:
    def __init__(self, value: str, token_type: TokenType, line: int, column: int):
        self.value = value
        self.token_type = token_type
        self.line = line
        self.column = column