
from compiler.lexer.lexer import Lexer
from compiler.parser.parser import Parser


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
        "goto watch\n"

code1 = "creature Dwarf #comentario1\n"\
        "faction erebor\n"\
        "health 100\n"\
        "vision 3\n"\
        "lifespan 600\n"\
        "start:\n"\
        "if b+a\n"\
        "\n"\
        "{\n"\
        "\n"\
        "faction=3\n"\
        "}\n"

code2 = "creature Dwarf\n"\
        "faction erebor\n"\
        "health 100\n"\
        "vision 3\n"\
        "lifespan 600\n"\
        "start:\n"\
        "goto watch\n"\
        "hit:\n"\
        "attack(enemy_dx, enemy_dy, 12)\n"\
        "goto watch\n"\

# TODO: testear cosas como Label1 + Label 2 , if goto Label1, 
# Todo: revisar el tipo de los header nodes.values
lexer = Lexer(code1)
lexer.tokenize()
# parser = Parser(lexer.tokens)
# program = parser.parse_program()

# lines = code1.splitlines()
# print("a")


# class A:
#     def __init__(self):
#         self.a= "a"
# b = A()
# if b:
#     print("b")


# if type("")==str:
#         print(1)

# print(int("-1"))
# f= "el perro"
# print(f"{f}{not'a'}wau")

# print(not 3)
# a={1,2}
# b={3}
# if a.intersection(b):
#     print(1)
# else:
#     print(a.intersection(b))

# a=5
# if not a:
#     print("b")
# else:
#       print("c")

# a1={1,2}
# a2={1,2}
# b={3,4}
# c={5}
# a3=a1.union(b,c)
# a2.update(b,c)
# a=[1,2]
# a1=[2,3]
# print(a+a1)
# print(a2)
# print(a3)

# a = [{1,2}, "aa"]
# a1, a2 = a
# print(a1)
# print(a2)

# if [{},None]:
#    print("a")
# else:
#    print("b")

# b = {'a': 1, 'b': 2, 'c':3}
# c =b.fromkeys(b,None)
# print(b)
# print(c)

# def hola():
#     return
# a = hola()
# print(a)


# import abc


# class A():
#     def __init__(self, a):
        
#         self.a =a
        

# class B(A): 
#     def __init__(self, a):
#         super().__init__(a)
#         b=2

# b=B(1)
# print(super(B))




# import math
# print(" \" a\" ")

# if 2==1:
#     print("a")
# elif 3==3:
#     print("b")
# else: 
#     print("c")

# a = True
# if a is not True:
#     print("F")
# if a is True:
#     print("T")

# a = {1: "a", 2: "b", 3: "c"}
# if 3 in a:
#     print(True)
# else: print(False)

# from compiler.lexer.token_type import TokenType
# from compiler.parser.action_language import ACTION_LANGUAGE
# print(TokenType.attack_token in ACTION_LANGUAGE.keys())


# class perro:
#     def __init__(self, name: str):
#         self.name = name

# def build(type, name: str):
#     return type(name)

# mi_perro = build(perro, "Paco")
# # print(mi_perro.name)
# from compiler.lexer.token_type import TokenType


# a ={TokenType.plus_token: True}
# b=TokenType.plus_token
# if b in a.keys():
#     print(a[b])

#  def _parse_primary(self):  #antiguo
#         # INT | STRING | IDENT  | perception | constant | function_call| '(' expr ')'
#         if self.current_token.token_type == TokenType.number_token:
#             node = NumberNode(self.current_token.value)
#             self._advance()
#             return node
        
#         elif self.current_token.token_type == TokenType.string_token:
#             node = StringNode(self.current_token.value)
#             self._advance()
#             return node
        
#         elif self.current_token.token_type == TokenType.identifier_token:
#             node = IdentifierNode(self.current_token.value)
#             self._advance()
#             return node
        
#         elif self.current_token.token_type == TokenType.perception_token:
#             node = PerceptionNode(identifier=self.current_token.value)
#             self._advance()
#             return node
        
#         elif self.current_token.token_type == TokenType.constant_token:
#             node = ConstantNode(identifier=self.current_token.value) 
#             self._advance()
#             return node

#         elif self.current_token.token_type == TokenType.function_token:
#            return self._parse_method(FunctionNode)

#         elif self.current_token.token_type == TokenType.open_parentesis_token:
#             self._advance()
#             expression = self._parse_expr()
#             if self.current_token.token_type == TokenType.close_parentesis_token:
#                 self._advance()
#                 return expression
#             raise Exception #todo
        
#         else:
#             raise Exception #todo

# class mochila:
#     def __init__(self, bag):
#         self.bag = bag



# l=[]
# bag=['carro']
# l.append(mochila(bag))
# for i in ['libro', "lapiz", 'libreta']:
#     bag=[i]
#     m = mochila(bag)
#     l.append(m)
    
# for j in l:
#     print(j.bag)

# a = None
# if a:
#     print("a")
# else:
#     print("b")