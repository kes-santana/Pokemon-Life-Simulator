class Creature:
    pass

class Context:
    creatures: dict[int, Creature] = {}   #id de la criatura, criatura
    methods: dict[str: function] = {}   #todo hay que llenarlo
