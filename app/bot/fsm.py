from aiogram.fsm.state import State, StatesGroup


class OnboardingStates(StatesGroup):
    timezone = State()
    active_time = State()
    active_days = State()
    focus_area = State()
    work_style = State()


class TeamCreateStates(StatesGroup):
    name = State()


class TeamEditStates(StatesGroup):
    call_link = State()


class ProfileEditStates(StatesGroup):
    timezone = State()
    active_time = State()
    active_days = State()
    focus_area = State()
    work_style = State()
    bio = State()
