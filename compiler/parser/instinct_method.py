class InstinctMethod:
    def __init__(self, identifier, count_of_params, return_type):
        self.identifier: str = identifier                   
        self.count_of_params: int = count_of_params          
        self.return_type = return_type
        # todo tener en cuenta que el return tiene que ser en semanticType
        # todo idea: qu se pase ya el tipo en un set y si el tipo es none entonces es {}