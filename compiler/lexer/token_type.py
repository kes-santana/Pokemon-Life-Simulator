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
    open_corchete_token = 'open_corchete_token'
    close_corchete_token = 'close_corchete_token'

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

    # acciones
    action_token = 'action_token'

    # funciones reservadas
    function_token = 'function_token'

    # constantes
    constant_token = 'constant_token'

    # percepciones
    perception_token = 'perception_token'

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