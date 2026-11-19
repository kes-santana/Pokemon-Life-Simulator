
from compiler.lexer.lexer_error import LexerError
from compiler.lexer.my_token import MyToken
from compiler.lexer.location import Location
from compiler.lexer.token_type import TokenType
from compiler.lexer.language import LANGUAGE

class Lexer:
    def __init__(self, code: str):
        self.code: str = code
        self.current_index: int = 0
        self.current_line: int = 1
        self.tokens: list[MyToken] = []
        self.lexer_error = LexerError()

    def _advance(self):
        self.current_index += 1

    def _get_keyword(self, word: str, default: TokenType | None = None) -> TokenType | None:
        return LANGUAGE.get(word, default)

    def _emit(self, value: str, token_type: TokenType, column: int) -> None:
        location = Location(line=self.current_line, column=column + 1)
        self.tokens.append(MyToken(value=value, token_type=token_type, location=location))

    def _tokenize_number(self, line: str, start: int):
        num = ""
        while self.current_index < len(line) and line[self.current_index].isdigit():
            num += line[self.current_index]
            self._advance()

        # Un numero no puede ir pegado a letras o '_' (p.ej. "12abc" es invalido).
        if self.current_index < len(line) and (line[self.current_index].isalpha() or line[self.current_index] == "_"):
            last_token = self.tokens[-1] if len(self.tokens) > 0 else None
            self.lexer_error.raise_lexer_exception(last_token, line[self.current_index], self.current_line, self.current_index)

        self._emit(num, TokenType.number_token, start)

    def _tokenize_string(self, line: str, start: str, start_column: int):
        text = ""
        # Saltar la comilla de apertura.
        self._advance()
        # Solo cierra la comilla con la que abrio, permitiendo la otra comilla dentro del texto.
        while self.current_index < len(line) and line[self.current_index] != start:
            text += line[self.current_index]
            self._advance()

        if self.current_index >= len(line):
            last_token = self.tokens[-1] if len(self.tokens) > 0 else None
            self.lexer_error.raise_lexer_exception(last_token, start, self.current_line, self.current_index)

        # Saltar la comilla de cierre.
        self._advance()
        self._emit(text, TokenType.string_token, start_column)

    def _tokenize_char_keyword(self, line: str):
        # Saltar espacios entre 'char' y el caracter.
        while self.current_index < len(line) and line[self.current_index].isspace():
            self._advance()

        # todo ver si aqui loq se deberia hacer es lanzar except
        if self.current_index >= len(line):
            return

        start = self.current_index
        char = line[self.current_index]
        self._advance()
        self._emit(char, TokenType.char_value_token, start)

    def _tokenize_comments(self, line: str, start: int):
        word = line[self.current_index:]
        self._emit(word, TokenType.hashtag_token, start)

    def tokenize(self) -> list[MyToken]:
        lines = self.code.splitlines()

        for line in lines:
            self.current_index = 0
            word = ""
            word_start = 0

            while self.current_index < len(line):
                c = line[self.current_index]

                # ver si es espacio en blanco (espacios, tabs, etc.)
                if c.isspace():
                    if word != "":
                        token_type = self._get_keyword(word, TokenType.identifier_token)
                        self._emit(word, token_type, word_start)
                        word = ""
                    self._advance()
                    continue

                # ver si es el caracter de un 'char' (p.ej. "char ." o "char #")
                if len(self.tokens) > 0 and self.tokens[-1].token_type == TokenType.char_token:
                    self._tokenize_char_keyword(line)
                    continue

                # ver si es un string
                if c in ('\'', '\"'):
                    if word != "":
                        token_type = self._get_keyword(word, TokenType.identifier_token)
                        self._emit(word, token_type, word_start)
                        word = ""
                    self._tokenize_string(line, c, self.current_index)
                    continue

                # ver si es un numero
                if c.isdigit():
                    if word == "":
                        self._tokenize_number(line, self.current_index)
                        continue
                    else:
                        word += c
                        self._advance()
                        continue

                # ver si es un label
                if c == ":" and word != "": #and self.current_index - len(word) == 1:
                    self._emit(word, TokenType.label_token, word_start)
                    self._advance()
                    word = ""
                    continue

                # ver si es un identificador
                if c.isalpha() or c == "_":
                    if word == "":
                        word_start = self.current_index
                    word += c
                    self._advance()
                    continue

                # ver si es un simbolo o un comentario
                if word != "":
                    token_type = self._get_keyword(word, TokenType.identifier_token)
                    self._emit(word, token_type, word_start)
                    word = ""

                # ver si es un comentario
                if c == "#":
                    self._tokenize_comments(line, self.current_index)
                    break

                # logica para ver si es un simbolo compuesto o simple
                cc = (c + line[self.current_index + 1]) if self.current_index + 1 < len(line) else c
                token_type = self._get_keyword(cc, None)
                if token_type is not None:
                    self._emit(cc, token_type, self.current_index)
                    self._advance()
                    self._advance()
                    continue

                token_type = self._get_keyword(c, None)
                if token_type is None:
                    last_token = self.tokens[-1] if len(self.tokens) > 0 else None
                    self.lexer_error.raise_lexer_exception(last_token, c, self.current_line, self.current_index)
                else:
                    self._emit(c, token_type, self.current_index)
                    self._advance()
                    continue

            if word != "":
                token_type = self._get_keyword(word, TokenType.identifier_token)
                self._emit(word, token_type, word_start)
                word = ""

            self._emit("\n", TokenType.end_exp_token, self.current_index)
            self.current_line += 1

        
        return self.tokens.append(MyToken('$', TokenType.end_code, Location(self.current_line, 1)))


if __name__ == "__main__":
    code = "creature Ent\n" \
        "faction fangorn\n"\
        "health 150\n"\
        "vision 4\n"\
        "lifespan 1000\n"\
        "start:\n"\
        "home_x = x\n"\
        "home_y = y\n"\
        "watch:\n"\
        "if enemy_dist == 1 goto hit\n"\
        "if enemies_near > 0 and roars_near == 0 goto warn\n"\
        "if x != home_x or y != home_y goto go_home\n"\
        "if health < 150 goto roots\n"\
        "wait(1)\n"\
        "goto watch\n"\
        "hit:\n"\
        "attack(enemy_dx, enemy_dy, 12)\n"\
        "goto watch\n"\
        "warn:\n"\
        "roar('hoom, hom, do not be hasty')\n"\
        "goto watch\n"\
        "roots:\n"\
        "consume(0, 0, 3, 3)\n"\
        "goto watch\n"\
        "go_home:\n"\
        "dx = (home_x > x) - (home_x < x)\n"\
        "dy = (home_y > y) - (home_y < y)\n"\
        "move(dx, dy, 1)\n"\
        "goto watch\n"\
        "# dwarf.ins\n"\
        "creature Dwarf\n"\
        "faction erebor\n"\
        "health 100\n"\
        "vision 3\n"\
        "lifespan 600\n"\
        "start:\n"\
        "if last_roar == 'khazad ai-menu' goto rescue\n"\
        "if object_dist == 1 and health < 100 goto mine\n"\
        "12\n"\
        "dx = random % 3 - 1\n"\
        "dy = random % 3 - 1\n"\
        "steps = 0\n"\
        "walk:\n"\
        "if steps >= 5 goto start\n"\
        "if enemy_dist == 1 goto shout\n"\
        "move(dx, dy, 1)\n"\
        "steps = steps + 1\n"\
        "goto walk\n"\
        "mine:\n"\
        "# never too greedily and too deep\n"\
        "if name(x + object_dx, y + object_dy) != 'Rock' goto start\n"\
        "consume(object_dx, object_dy, 20, 20)\n"\
        "goto start\n"\
        "shout:\n"\
        "roar('khazad ai-menu')\n"\
        "goto start\n"\
        "rescue:\n"\
        "say('and my axe')\n"\
        "move(ally_dx, ally_dy, 2)\n"\
        "goto start"
    code1 = "terrain Grass\n"\
        "char .\n"\
        "resource_max 100\n"\
        "regen 2"
    code2 = "object Rock\n"\
        "char #\n"\
        "resource_max 100"
    code3 = "hoy#voy a buscar el pan\n"\
        "busco"

    lexer = Lexer(code2)
    lexer.tokenize()
    for t in lexer.tokens:
        print(t.value)
       