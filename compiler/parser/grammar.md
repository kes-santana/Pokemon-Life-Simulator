/* ============================================================
   GRAMÁTICA DEL LENGUAJE INSTINCT (.ins)
   ============================================================ */

program        -> header body

header         -> header_item { header_item }
header_item    -> 'creature' IDENT
                | 'faction' IDENT
                | 'health' INT
                | 'vision' INT
                | 'lifespan' INT

body           -> { line }
line           -> label
                | assignment
                | action
                | goto
                | if_goto

label          -> IDENT ':'
assignment     -> IDENT '=' expr
action         -> action_name '(' [ arg_list ] ')'
goto           -> 'goto' IDENT
if_goto        -> 'if' expr 'goto' IDENT

arg_list       -> expr { ',' expr }

expr           -> or_expr
or_expr        -> and_expr { 'or' and_expr }
and_expr       -> comp_expr { 'and' comp_expr }
comp_expr      -> add_expr [ comp_op add_expr ]
comp_op        -> '<' | '<=' | '>' | '>=' | '==' | '!='
add_expr       -> mul_expr { ('+' | '-') mul_expr }
mul_expr       -> unary_expr { ('*' | '/' | '%') unary_expr }
unary_expr     -> ('-' | 'not') unary_expr
                | primary
primary        -> INT
                | STRING
                | IDENT
                | perception
                | constant
                | function_call
                | '(' expr ')'

function_call  -> function_name '(' [ arg_list ] ')'

action_name    -> 'wait'
                | 'move'
                | 'attack'
                | 'consume'
                | 'reproduce'
                | 'roar'
                | 'say'

function_name  -> 'see'
                | 'name'

perception     -> 'health'
                | 'age'
                | 'lifespan'
                | 'vision'
                | 'species'
                | 'faction'
                | 'x'
                | 'y'
                | 'terrain_here'
                | 'reserve_here'
                | 'width'
                | 'height'
                | 'tick'
                | 'total_creatures'
                | 'total_allies'
                | 'total_enemies'
                | 'random'
                | 'allies_near'
                | 'enemies_near'
                | 'objects_near'
                | 'enemy_dist'
                | 'enemy_dx'
                | 'enemy_dy'
                | 'ally_dist'
                | 'ally_dx'
                | 'ally_dy'
                | 'object_dist'
                | 'object_dx'
                | 'object_dy'
                | 'roars_near'
                | 'last_roar'

constant       -> 'NONE'
                | 'GROUND'
                | 'OBJECT'
                | 'ALLY'
                | 'ENEMY'

/* ============================================================
   GRAMÁTICA DE TERRENOS (.te)
   ============================================================ */

terrain_file   -> terrain_decl
terrain_decl   -> 'terrain' IDENT 'char' CHAR 'resource_max' INT 'regen' INT

/* ============================================================
   GRAMÁTICA DE OBJETOS (.ob)
   ============================================================ */

object_file    -> object_decl
object_decl    -> 'object' IDENT 'char' CHAR 'resource_max' INT

/* ============================================================
   GRAMÁTICA DE MAPAS (.map)
   ============================================================ */

map_file       -> IDENT { map_row }
map_row        -> CHAR { CHAR }
