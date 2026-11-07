from token_type import TokenType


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

    # palabras reservadas
    'if': TokenType.if_token,
    'goto': TokenType.goto_token,
    'and': TokenType.and_token,
    'or': TokenType.or_token,
    'not': TokenType.not_token,

    # cabecera de criaturas
    'creature': TokenType.creature_token,
    'faction': TokenType.faction_token,
    'health': TokenType.health_token,
    'vision': TokenType.vision_token,
    'lifespan': TokenType.lifespan_token,

    # acciones
    'wait': TokenType.wait_token,
    'move': TokenType.move_token,
    'attack': TokenType.attack_token,
    'consume': TokenType.consume_token,
    'reproduce': TokenType.reproduce_token,
    'roar': TokenType.roar_token,
    'say': TokenType.say_token,

    # funciones reservadas
    'see': TokenType.see_token,
    'name': TokenType.name_token,

    # constantes
    'NONE': TokenType.constant_none_token,
    'GROUND': TokenType.constant_ground_token,
    'OBJECT': TokenType.constant_object_token,
    'ALLY': TokenType.constant_ally_token,
    'ENEMY': TokenType.constant_enemy_token,

    # percepciones 
    'age': TokenType.age_token,
    'species': TokenType.species_token,
    'x': TokenType.x_token,
    'y': TokenType.y_token,
    'terrain_here': TokenType.terrain_here_token,
    'reserve_here': TokenType.reserve_here_token,
    'width': TokenType.width_token,
    'height': TokenType.height_token,
    'tick': TokenType.tick_token,
    'total_creatures': TokenType.total_creatures_token,
    'total_allies': TokenType.total_allies_token,
    'total_enemies': TokenType.total_enemies_token,
    'random': TokenType.random_token,
    'allies_near': TokenType.allies_near_token,
    'enemies_near': TokenType.enemies_near_token,
    'objects_near': TokenType.objects_near_token,
    'enemy_dist': TokenType.enemy_dist_token,
    'enemy_dx': TokenType.enemy_dx_token,
    'enemy_dy': TokenType.enemy_dy_token,
    'ally_dist': TokenType.ally_dist_token,
    'ally_dx': TokenType.ally_dx_token,
    'ally_dy': TokenType.ally_dy_token,
    'object_dist': TokenType.object_dist_token,
    'object_dx': TokenType.object_dx_token,
    'object_dy': TokenType.object_dy_token,
    'roars_near': TokenType.roars_near_token,
    'last_roar': TokenType.last_roar_token,

    # terrenos
    'terrain': TokenType.terrain_token,
    'char': TokenType.char_token,
    'resource_max': TokenType.resource_max_token,
    'regen': TokenType.regen_token,

    # objetos
    'object': TokenType.object_token

}
