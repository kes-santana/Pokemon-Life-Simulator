from import_script import *

class Parser:
    def __init__(self, tokens: list[MyToken]):
        self.tokens = tokens
        self.current_index = 0
        self.current_token = tokens[0]

    def _advance(self):
        self.current_index += 1
        self.current_token = self.tokens[self.current_index]
    
    def parse_program(self) -> ASTNode:
        header_node = self._parse_header() #-> HeaderNode
        body_node = self._parse_body()
        return ProgramNode(header_node, body_node)

    def _parse_header(self) -> ASTNode:
        heder_nodes = []
        while self.current_token.token_type != TokenType.label_token:
            if self.current_token.token_type == TokenType.creature_token:
                self._advance()
                if self.current_token.token_type == TokenType.identifer_token:
                    heder_nodes.append(HeaderCreatureNode(self.current_token))
                    self._advance()
                else:
                    raise Exception #TODO: Programar los errores de parser(semantica)
               
            elif self.current_token.token_type == TokenType.faction_token:
                self._advance()
                if self.current_token.token_type == TokenType.identifer_token:
                    heder_nodes.append(HeaderFactionNode(self.current_token))
                    self._advance()
                else:
                    raise Exception #TODO: Programar los errores de parser(semantica)
                
            elif self.current_token.token_type == TokenType.health_token:
                self._advance()
                if self.current_token.token_type == TokenType.number_token:
                    heder_nodes.append(HeaderHealthNode(self.current_token))
                    self._advance()
                else:
                    raise Exception #TODO: Programar los errores de parser(semantica)
                
            elif self.current_token.token_type == TokenType.vision_token:
                self._advance()
                if self.current_token.token_type == TokenType.number_token:
                    heder_nodes.append(HeaderVisionNode(self.current_token))
                    self._advance()
                else:
                    raise Exception #TODO: Programar los errores de parser(semantica)
                
            elif self.current_token.token_type == TokenType.lifespan_token:
                self._advance()
                if self.current_token.token_type == TokenType.number_token:
                    heder_nodes.append(HeaderLifespanNode(self.current_token))
                    self._advance()
                else:
                    raise Exception #TODO: Programar los errores de parser(semantica)
                
            elif self.current_token.token_type == TokenType.end_exp_token:
                self._advance()
            
            else:
                raise Exception
        return HeaderNode(heder_nodes)
    
