from abc import ABC, abstractmethod

from compiler.lexer.location import Location

class ASTNode(ABC):
    def __init__(self, location: Location):
        super().__init__()
        self.location = location
        
    @abstractmethod
    def check_semantic(self):
        pass

    @abstractmethod
    def check_scope(self):
        pass

    @abstractmethod
    def evaluate(self):
        pass