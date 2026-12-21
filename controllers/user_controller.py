import os
import logging
from typing import List, Optional
from utils.json_handler import save_json, load_json
from models.user_model import User

USER_FOLDER = "data/users/"
SETTINGS_FILE = "config/settings.json"

logger = logging.getLogger(__name__)

class UserController:

    @staticmethod
    def create_user(name: str, age: Optional[int] = None, gender: Optional[str] = None, height: Optional[float] = None) -> User:
        try:
            user = User(name=name, age=age, gender=gender, height=height)
            file = os.path.join(USER_FOLDER, f"{name}.json")
            save_json(file, user.to_dict())
            logger.info(f"User '{name}' created successfully.")
            return user
        except Exception as e:
            logger.error(f"Failed to create user '{name}': {e}")
            raise

    @staticmethod
    def get_users() -> List[str]:
        try:
            users = []
            if not os.path.exists(USER_FOLDER):
                return users
            for f in os.listdir(USER_FOLDER):
                if f.endswith(".json"):
                    users.append(f.replace(".json", ""))
            return users
        except Exception as e:
            logger.error(f"Failed to retrieve user list: {e}")
            return []

    @staticmethod
    def load_user(name: str) -> Optional[User]:
        try:
            file = os.path.join(USER_FOLDER, f"{name}.json")
            data = load_json(file)
            if data:
                return User.from_dict(data)
            return None
        except Exception as e:
            logger.error(f"Failed to load user '{name}': {e}")
            return None

    @staticmethod
    def save_user(user: User) -> bool:
        try:
            file = os.path.join(USER_FOLDER, f"{user.name}.json")
            success = save_json(file, user.to_dict())
            if success:
                logger.debug(f"User '{user.name}' data saved.")
            return success
        except Exception as e:
            logger.error(f"Failed to save user '{user.name}': {e}")
            return False


class ActiveUserManager:

    @staticmethod
    def set_user(name: str):
        try:
            settings = load_json(SETTINGS_FILE)
            settings["active_user"] = name
            save_json(SETTINGS_FILE, settings)
            logger.info(f"Active user set to '{name}'.")
        except Exception as e:
            logger.error(f"Failed to set active user to '{name}': {e}")

    @staticmethod
    def get_user_name() -> Optional[str]:
        try:
            settings = load_json(SETTINGS_FILE)
            return settings.get("active_user")
        except Exception as e:
            logger.error(f"Failed to get active user name: {e}")
            return None

    @classmethod
    def get_user(cls) -> Optional[User]:
        try:
            name = cls.get_user_name()
            if name:
                return UserController.load_user(name)
            return None
        except Exception as e:
            logger.error(f"Failed to get active user object: {e}")
            return None
