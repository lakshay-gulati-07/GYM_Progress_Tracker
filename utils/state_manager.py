import logging
from controllers.user_controller import UserController, ActiveUserManager

logger = logging.getLogger(__name__)

class StateManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(StateManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.current_user = ActiveUserManager.get_user()
        self.active_page = "Dashboard"
        self.settings = {
            "units": "kg",
            "theme": "Dark"
        }
        self._initialized = True
        logger.info("StateManager initialized.")

    def set_user(self, username):
        ActiveUserManager.set_user(username)
        self.current_user = ActiveUserManager.get_user()
        logger.info(f"State updated: User set to {username}")

    def get_user_name(self):
        return self.current_user.name if self.current_user else None
