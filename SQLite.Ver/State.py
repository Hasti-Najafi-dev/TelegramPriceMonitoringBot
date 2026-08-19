from enum import Enum

class State(Enum):
    MAIN_MENU = 'main_menu'
    WAITING_FOR_CHANNEL_ID = 'waiting_for_channel_id'
    MANAGING_CHANNELS = 'managing_channels'