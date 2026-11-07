from enum import Enum

class TokenType(Enum):

    # ver la parte de los mapas
    
    # tipos
    number_token = 'number_token'
    string_token = 'string_token'

    # operadores
    plus_token = 'plus_token'
    minus_token = 'minus_token'
    asther_token = 'asther_token'
    div_token = 'div_token'
    pow_token = 'pow_token'
    module_token = 'module_token'
    asign_token = 'asign_token'
    open_parentesis_token = 'open_parentesis_token'
    close_parentesis_token = 'close_parentesis_token'

    # comparadores
    less_token = 'less_token'
    less_equal_token = 'less_equal_token'
    great_token = 'great_token'
    great_equal_token = 'great_equal_token'
    equal_token = 'equal_token'
    diference_token = 'diference_token'

    identifier_token = 'identifier_token'
    label_token = 'label_token'


    # palabras reservadas
    if_token = 'if_token'
    goto_token = 'goto_token'
    and_token = 'and_token'
    or_token = 'or_token'
    not_token = 'not_token'
    
    # cabecera de criaturas
    creature_token = 'creature_token'
    faction_token = 'faction_token' 
    health_token = 'health_token'
    vision_token = 'vision_token'
    lifespan_token = 'lifespan_token'

    # acciones
    wait_token = 'wait_token'
    move_token = 'move_token'
    attack_token = 'attack_token'
    consume_token = 'consume_token'
    reproduce_token = 'reproduce_token'
    roar_token = 'roar_token'
    say_token = 'say_token'

    # funciones reservadas
    see_token = 'see_token'
    name_token = 'name_token'

    # constantes
    constant_none_token = 'constant_none_token'
    constant_ground_token = 'constant_ground_token'
    constant_object_token = 'constant_object_token'
    constant_ally_token = 'constant_ally_token'
    constant_enemy_token = 'constant_enemy_token'

    # percepciones
    age_token = 'age_token'
    species_token = 'species_token'
    x_token = 'x_token'
    y_token = 'y_token'
    terrain_here_token = 'terrain_here_token'
    reserve_here_token = 'reserve_here_token'
    width_token = 'width_token'
    height_token = 'height_token'
    tick_token = 'tick_token'
    total_creatures_token = 'total_creatures_token'
    total_allies_token = 'total_allies_token'
    total_enemies_token = 'total_enemies_token'
    random_token = 'random_token'
    allies_near_token = 'allies_near_token'
    enemies_near_token = 'enemies_near_token'
    objects_near_token = 'objects_near_token'
    enemy_dist_token = 'enemy_dist_token'
    enemy_dx_token = 'enemy_dx_token'
    enemy_dy_token = 'enemy_dy_token'
    ally_dist_token = 'ally_dist_token'
    ally_dx_token = 'ally_dx_token'
    ally_dy_token = 'ally_dy_token'
    object_dist_token = 'object_dist_token'
    object_dx_token = 'object_dx_token'
    object_dy_token = 'object_dy_token'
    roars_near_token = 'roars_near_token'
    last_roar_token = 'last_roar_token'

    # terrenos
    terrain_token = 'terrain_token'
    char_token = 'char_token'
    char_value_token = 'char_value_token'
    resource_max_token = 'resource_max_token'
    regen_token = 'regen_token'
    
    # objetos
    object_token = 'object_token'

    # others
    hashtag_token = 'hashtag_token'
    coma_token = 'coma_token'
    two_points_token = 'two_points_token'
    end_exp_token = 'end_exp_token'
    end_code = 'end_code'