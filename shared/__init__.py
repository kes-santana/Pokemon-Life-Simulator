# la idea es q el AST nunca ve a una creature ni a un world , solo habla con un ctx, cuando evalua health llama ctx.lookup("health",line) y recibe
# un numero y yo decido d donde sale


# Lo que el debe de hacer
# Nodos de expresion con evaluate (ctx) Number Text Name Call BinaryOp UnaryOp, los tipos mezclados lanzarian runtimeerror con la linea
# Nodos de linea con execute (ctx) label goto ifgoto assign actioncall
# ejemplo goto o ifgoto llama a ctx.jump(LABEL)
# 
# Tambien [rogram con los campos de programlike . labels es {nombre: indice en statements} y debe incluir "start". el cuerpo empieza en start:    
# y bueno el compilador compile_source(text, register (catalog)) -> Program. recibe el register como parametro (no lo importa) y valida con el nombres desconocidos
# cabecera completa etc
# Q el program sea solo de lectura despues de compilar 
# 
# la solucion de no compilar 50 veces si tenemos 50 criaturas del mismo tipo  en el mapa es esta separacion del program y el creature, es decir
# el program es la especie compilada se crea una vez al arrancar, es inmutable y se comparte y creature es el individuo como tal, osea solo guarda su estado y una referencia al program
# cuando nace una criatura no se compila nada solo se reutiliza el mismo program 
# el ast no se actualiza pq no guarda estados todo lo q cambia vive en la criatura en el ctx y el ast lo lee cada vez a traves del ctx  