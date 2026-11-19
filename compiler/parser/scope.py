class Scope:
    def __init__(self, parent: Scope | None):
        self.parent = parent
        self.data = {}
    
    def add_data(self, identifier: str, value):
        self.data[identifier] = value

    def get_data(self, identifier: str):
        value = self.data.get(identifier)
        if value:
            return value
        else: 
            if self.parent:
                return self.parent.get_data(identifier)
            else:
                return None
        