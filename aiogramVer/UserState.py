from aiogram.fsm.state import State, StatesGroup

class BotStates(StatesGroup):
    main_menue = State()
    waiting_for_channel_id = State()
    managing_channels = State()