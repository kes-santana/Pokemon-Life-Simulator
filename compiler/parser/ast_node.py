from abc import ABC, abstractmethod

class ASTNode(ABC):
    def __init__(self):
        super().__init__()
        
    @abstractmethod
    def check_semantic(self):
        pass

    @abstractmethod
    def check_scope(self):
        pass

    @abstractmethod
    def evaluate(self):
        pass