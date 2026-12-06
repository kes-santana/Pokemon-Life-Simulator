from compiler.parser.import_script import *
from compiler.parser.parser_error import ParserError


class Parser:
    def __init__(self, tokens: list[MyToken]):
        self.tokens = tokens
        self.current_index = 0
        self.current_token = tokens[0]
        self.parser_error = ParserError()

        self.header_nodes = {CREATURE: [HeaderCreatureNode, TokenType.identifier_token],
                            FACTION: [HeaderFactionNode, TokenType.identifier_token],
                            HEALTH: [HeaderHealthNode, TokenType.number_token],
                            VISION: [HeaderVisionNode, TokenType.number_token],
                            LIFESPAN: [HeaderLifespanNode, TokenType.number_token]}

        self.primary_nodes = {TokenType.number_token: NumberNode, TokenType.string_token: StringNode,
                            TokenType.identifier_token: IdentifierNode, TokenType.constant_token: ConstantNode,
                            TokenType.perception_token: PerceptionNode}

        self.unary_nodes = {TokenType.minus_token: NegativeExpressionNode, TokenType.not_token: NotExpressionNode}
        
        self.comp_nodes = {TokenType.less_token: LessNode, TokenType.less_equal_token: LessEqualNode,
                        TokenType.great_token: GreatNode, TokenType.great_equal_token: GreatEqualNode,
                        TokenType.equal_token: EqualNode, TokenType.diference_token: DiferenceNode}
        
        self.arihtmetic_nodes_lv1 = {TokenType.plus_token: PlusNode, TokenType.minus_token: MinusNode}
        self.arihtmetic_nodes_lv2 = {TokenType.asther_token: MultNode, TokenType.div_token: DivNode, TokenType.module_token: ModuleNode}
        self.arihtmetic_nodes_lv3 = {TokenType.pow_token: PowNode}

    def _advance(self):
        self.current_index += 1
        self.current_token = self.tokens[self.current_index]
    
    def parse_program(self) -> ASTNode:
        global_scope = Scope(None)
        header_node = self._parse_header(global_scope) #-> HeaderNode
        self._verify_head(header_node)
        
        if self.current_token.token_type != TokenType.label_token or self.current_token.value != "start": #todo revisar
            self.parser_error.sintax_exception(actual_token=self.current_token, expected='label expression')
        
        body_node = self._parse_body(global_scope) #-> BodyNode
        if self.current_token.token_type != TokenType.end_code_token: #todo revisar
            self.parser_error.sintax_exception(actual_token=self.current_token, expected='valid expression')
        return ProgramNode(header_node, body_node, Location(1, 1), global_scope)
    
    def _parse_header(self, scope: Scope) -> ASTNode:
        header_nodes = []
        while self.current_token.token_type != TokenType.label_token:
            if self.current_token.token_type in (TokenType.end_exp_token, TokenType.hashtag_token):
                self._advance()
            
            elif self.current_token.value in self.header_nodes:
                node_type, next_token_type_requeriment = self.header_nodes[self.current_token.value]
                node_location = self.current_token.location
                self._advance()
                if self.current_token.token_type == next_token_type_requeriment:
                    
                    header_nodes.append(
                        node_type(self.current_token.value, node_location, scope))
                    self._advance()
                else:   #TODO: revisar
                    self.parser_error.sintax_exception(self.current_token, f'se necesita un {next_token_type_requeriment.value}')
           
            else:   #TODO: revisar
                break
                # self.parser_error.sintax_exception(self.current_token, f'se necesita un campo correspondiente\
                #                                          a la cabecera')
            
        return HeaderNode(header_nodes, Location(1, 1), scope) #todo ver aqui si el location funciona
    
    def _parse_body(self, scope):
        body_nodes = []
        body_location = self.current_token.location

        while self.current_token.token_type != TokenType.end_code_token:
            if self.current_token.token_type in (TokenType.end_exp_token, TokenType.hashtag_token):
                self._advance()
            
            elif self.current_token.token_type == TokenType.label_token:
                instruction_number = len(body_nodes) - 1
                body_nodes.append(LabelNode(self.current_token.value, instruction_number, self.current_token.location, scope=scope))
                self._advance()
            
            elif self.current_token.token_type == TokenType.identifier_token:
                asigment_node = self._parse_asigment(scope)
                body_nodes.append(asigment_node)
                self._advance()
            
            elif self.current_token.token_type == TokenType.goto_token:
                goto_node = self._parse_goto(scope)
                body_nodes.append(goto_node)
            
            elif self.current_token.token_type == TokenType.if_token:
                if_node = self._parse_if(scope)
                body_nodes.append(if_node)

            elif self.current_token.token_type == TokenType.action_token:
                action_node = self._parse_action(scope)
                body_nodes.append(action_node)
            
            else:
                break

        return BodyNode(body_nodes, body_location, scope)

                    
            
    
    def _parse_asigment(self, scope: Scope) -> ASTNode:
        name_var = self.current_token.value
        self._advance()
        if self.current_token.token_type == TokenType.asign_token:
            location = self.current_token.location
            self._advance()
            value = self._parse_expr(scope)
            return AsignNode(identifier= name_var, value= value, location=location, scope=scope)
        else: #todo revisar
            self.parser_error.sintax_exception(self.current_token, 'se necesita un =')
            
        

    def _parse_goto(self, scope: Scope) -> ASTNode:
        location = self.current_token.location  
        self._advance()
        if self.current_token.token_type == TokenType.identifier_token:
            goto_node = GoToNode(self.current_token.value, location=location, scope=scope)
            self._advance()
            return  goto_node
        else: #TODO:revisar
            self.parser_error.sintax_exception(self.current_token, 'se necesita un identificador') 
        
    def _parse_if(self, scope: Scope) -> ASTNode:
        location = self.current_token.location
        self._advance()
        condition = self._parse_expr(scope)

        if self.current_token.token_type == TokenType.goto_token:
            goto_node = self._parse_goto(scope)
            return ConditionalNode(condition, goto_node, location, scope)
        
        else:
            if_body = self._parse_if_body(scope)
            return ConditionalNode(condition, if_body, location, scope)
        
    def _parse_action(self, scope: Scope) -> ASTNode:
        return self._parse_method(ActionNode, scope)
    

    def _parse_method(self, node_type: type, scope: Scope) -> ASTNode:
        identifier = self.current_token.value
        location = self.current_token.location
        self._advance()
        if self.current_token.token_type == TokenType.open_parentesis_token:
            self._advance()
            params = self._parse_params(scope)
            if self.current_token.token_type == TokenType.close_parentesis_token:
                self._advance()
                return node_type(identifier, params, location, scope)
            else: #todo revisar
               self.parser_error.sintax_exception(self.current_token, 'se necesita un )')
        else: #todo revisar
           self.parser_error.sintax_exception(self.current_token, 'se necesita un (')
    
    def _parse_if_body(self, scope_parent: Scope) -> ASTNode: #TODO: revisar
            while self.current_token.token_type == TokenType.end_exp_token:
                self._advance()

            if self.current_token.token_type == TokenType.open_corchete_token:
                scope = Scope(scope_parent)
                self._advance()
                body_node = self._parse_body(scope)
                if self.current_token.token_type == TokenType.close_corchete_token:
                    self._advance()
                    return body_node
                else: #todo revisar
                   self.parser_error.sintax_exception(self.current_token, 'se necesita un }') 
            else: #todo revisar
               self.parser_error.sintax_exception(self.current_token, 'se necesita un if body')

    def _parse_params(self, scope: Scope) -> list[ASTNode]:
        params = []
        expression = self._parse_expr(scope)
        params.append(expression)
        while self.current_token.token_type == TokenType.coma_token:
            self._advance()
            expression = self._parse_expr(scope)
            params.append(expression)
        return params

    def _parse_expr(self, scope: Scope) -> ASTNode:
        return self._parse_or_expr(scope)
        
    def _parse_or_expr(self, scope: Scope) -> ASTNode:
        left = self._parse_and_expr(scope)
        while self.current_token.token_type == TokenType.or_token:
            location = self.current_token.location
            self._advance()
            right = self._parse_and_expr(scope)
            left = OrNode(left, right, location, scope)
        return left

    def _parse_and_expr(self, scope: Scope) -> ASTNode:
        left = self._parse_comp_expr(scope)
        while self.current_token.token_type == TokenType.and_token:
            location = self.current_token.location 
            self._advance()
            right = self._parse_comp_expr(scope)
            left = AndNode(left, right, location, scope)
        return left

    def _parse_comp_expr(self, scope: Scope) -> ASTNode:
        left = self._parse_add_expr(scope)
        while self.current_token.token_type in self.comp_nodes.keys():
            node_type = self.current_token.token_type
            location = self.current_token.location
            self._advance()
            right = self._parse_add_expr(scope)
            left = self.comp_nodes[node_type](left, right, location, scope)
        return left

    def _parse_add_expr(self, scope: Scope) -> ASTNode:
        left = self._parse_mult_expr(scope)
        while self.current_token.token_type in self.arihtmetic_nodes_lv1.keys():
            node_type = self.current_token.token_type
            location = self.current_token.location
            self._advance()
            right = self._parse_mult_expr(scope)
            left = self.arihtmetic_nodes_lv1[node_type](left, right, location, scope)
        return left

    def _parse_mult_expr(self, scope: Scope) -> ASTNode:
        left = self._parse_pow_expr(scope)
        while self.current_token.token_type in self.arihtmetic_nodes_lv2.keys():
            node_type = self.current_token.token_type
            location = self.current_token.location
            self._advance()
            right = self._parse_pow_expr(scope)
            left = self.arihtmetic_nodes_lv2[node_type](left, right, location, scope)
        return left
    
    def _parse_pow_expr(self, scope: Scope):
        left = self._parse_unary_expr(scope)
        while self.current_token.token_type in self.arihtmetic_nodes_lv3.keys():
            node_type = self.current_token.token_type
            location = self.current_token.location
            right = self._parse_unary_expr(scope)
            left = self.arihtmetic_nodes_lv3[node_type](left, right, location, scope)
        return left

    def _parse_unary_expr(self, scope: Scope):
        # ('-', 'not') unary_expr| primary
        if self.current_token.token_type in self.unary_nodes.keys():
            node_type = self.current_token.token_type
            location = self.current_token.location
            self._advance()
            value = self._parse_unary_expr(scope)
            return self.unary_nodes[node_type](value, location, scope)
        return self._parse_primary(scope)

    def _parse_primary(self, scope: Scope):
        # INT | STRING | IDENT  | perception | constant | function_call| '(' expr ')'
        if self.current_token.token_type in self.primary_nodes:
            node = self.primary_nodes[self.current_token.token_type](
                    self.current_token.value, self.current_token.location, scope)
            self._advance()
            return node

        elif self.current_token.token_type == TokenType.function_token:
           return self._parse_method(FunctionNode, scope)

        elif self.current_token.token_type == TokenType.open_parentesis_token:
            self._advance()
            expression = self._parse_expr(scope)
            if self.current_token.token_type == TokenType.close_parentesis_token:
                self._advance()
                return expression
            self.parser_error.sintax_exception(self.current_token, 'se necesita un )') #todo revisar
        
        else: #todo revisar
            self.parser_error.sintax_exception(self.current_token, 'value expression')

        
    def _verify_head(self, header: HeaderNode):
        # verificar que el primer atributo de la cabecera se Creature
        if type(header.instructions[0]) != HeaderCreatureNode:
            self.parser_error.header_sintax_exception(header.instructions[0].location,
             f"el atributo 'Creature' no se encuentra al principio de la cabecera")
            
        code_header_types = self.header_nodes.fromkeys(self.header_nodes, False)
        for i in header.instructions:
            for j in self.header_nodes.keys():
                if self.header_nodes[j][0] == type(i):
                    atribute = j
                
                    #verificar que no hayan atributos repetidos
                    if code_header_types[j] == True:
                        self.parser_error.header_sintax_exception(i.location,
                            f"el atributo '{atribute}' de la cabecera se encuentra repetido")
                    else:
                        code_header_types[j] = True
                        break
        
        #verificar que esten todos los atributos necesarios en la cabecera
        for k, v in code_header_types.items():
            if not v:
                self.parser_error.header_sintax_exception(self.current_token.location,
                                f"el atributo '{k}' no se encuentra en la cabecera")
            
            
            
