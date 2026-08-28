from enum import Enum

class State(Enum):
    MAIN_MENU = 'main_menu'
    WAITING_FOR_CHANNEL_ID = 'waiting_for_channel_id'
    MANAGING_CHANNELS = 'managing_channels'
    
    
    
class UserState:
    def __init__(self):
        self.user_state = {}

    def set_state(self, userID, state):
        self.user_state[userID] = state
        
    def get_state(self, userID):
        if userID in self.user_state.keys():
            return self.user_state[userID]
        
    