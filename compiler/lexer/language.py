from compiler.lexer.token_type import TokenType


LANGUAGE = {
    # operadores
    '+': TokenType.plus_token,
    '-': TokenType.minus_token,
    '*': TokenType.asther_token,
    '/': TokenType.div_token,
    '**': TokenType.pow_token,
    '%': TokenType.module_token,
    '=': TokenType.asign_token,
    '(': TokenType.open_parentesis_token,
    ')': TokenType.close_parentesis_token,

    # comparadores
    '<': TokenType.less_token,
    '<=': TokenType.less_equal_token,
    '>': TokenType.great_token,
    '>=': TokenType.great_equal_token,
    '==': TokenType.equal_token,
    '!=': TokenType.diference_token,

    '#': TokenType.hashtag_token,
    ',': TokenType.coma_token,
    ':': TokenType.two_points_token,
    '{': TokenType.open_corchete_token,
    '}': TokenType.close_corchete_token,

    # palabras reservadas
    'if': TokenType.if_token,
    'goto': TokenType.goto_token,
    'and': TokenType.and_token,
    'or': TokenType.or_token,
    'not': TokenType.not_token,

    # cabecera de criaturas
    'creature': TokenType.perception_token,
    'faction': TokenType.perception_token,
    'health': TokenType.perception_token,
    'vision': TokenType.perception_token,
    'lifespan': TokenType.perception_token,

    # acciones
    'wait': TokenType.action_token,
    'move': TokenType.action_token,
    'attack': TokenType.action_token,
    'consume': TokenType.action_token,
    'reproduce': TokenType.action_token,
    'roar': TokenType.action_token,
    'say': TokenType.action_token,

    # funciones reservadas
    'see': TokenType.function_token,
    'name': TokenType.function_token,

    # constantes
    'NONE': TokenType.constant_token,
    'GROUND': TokenType.constant_token,
    'OBJECT': TokenType.constant_token,
    'ALLY': TokenType.constant_token,
    'ENEMY': TokenType.constant_token,

    # percepciones 
    'age': TokenType.perception_token,
    'species': TokenType.perception_token,
    'x': TokenType.perception_token,
    'y': TokenType.perception_token,
    'terrain_here': TokenType.perception_token,
    'reserve_here': TokenType.perception_token,
    'width': TokenType.perception_token,
    'height': TokenType.perception_token,
    'tick': TokenType.perception_token,
    'total_creatures': TokenType.perception_token,
    'total_allies': TokenType.perception_token,
    'total_enemies': TokenType.perception_token,
    'random': TokenType.perception_token,
    'allies_near': TokenType.perception_token,
    'enemies_near': TokenType.perception_token,
    'objects_near': TokenType.perception_token,
    'enemy_dist': TokenType.perception_token,
    'enemy_dx': TokenType.perception_token,
    'enemy_dy': TokenType.perception_token,
    'ally_dist': TokenType.perception_token,
    'ally_dx': TokenType.perception_token,
    'ally_dy': TokenType.perception_token,
    'object_dist': TokenType.perception_token,
    'object_dx': TokenType.perception_token,
    'object_dy': TokenType.perception_token,
    'roars_near': TokenType.perception_token,
    'last_roar': TokenType.perception_token,

    # terrenos
    'terrain': TokenType.terrain_token,
    'char': TokenType.char_token,
    'resource_max': TokenType.resource_max_token,
    'regen': TokenType.regen_token,

    # objetos
    'object': TokenType.object_token

}
