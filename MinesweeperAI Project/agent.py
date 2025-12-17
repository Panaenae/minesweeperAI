from abc import ABC, abstractmethod

class Agent(ABC):

    class Action:
        LEAVE = 'LEAVE'
        UNCOVER = 'UNCOVER'
        FLAG = 'FLAG'
        UNFLAG = 'UNFLAG'

        def __init__(self, action_type, x=None, y=None):
            self.type = action_type
            self.x = x
            self.y = y

    @abstractmethod
    def get_action(self, percept_number: int) -> Action:
       
        pass
