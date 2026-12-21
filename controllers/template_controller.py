import os
import logging
from utils.json_handler import save_json, load_json
from models.template_model import Template
from utils.predefined_templates import PREDEFINED_TEMPLATES

TEMPLATE_FOLDER = "data/templates/"

logger = logging.getLogger(__name__)

class TemplateController:

    @staticmethod
    def save_template(template: Template):
        try:
            file = os.path.join(TEMPLATE_FOLDER, f"{template.name}.json")
            save_json(file, template.to_dict())
            logger.info(f"Template '{template.name}' saved successfully.")
        except Exception as e:
            logger.error(f"Failed to save template '{template.name}': {e}")
            raise

    @staticmethod
    def get_templates():
        templates = []
        try:
            if not os.path.exists(TEMPLATE_FOLDER):
                return templates
            for f in os.listdir(TEMPLATE_FOLDER):
                if f.endswith(".json"):
                    data = load_json(os.path.join(TEMPLATE_FOLDER, f))
                    if data:
                        templates.append(Template.from_dict(data))
            return templates
        except Exception as e:
            logger.error(f"Failed to retrieve templates: {e}")
            return []

    @staticmethod
    def delete_template(name: str):
        try:
            file = os.path.join(TEMPLATE_FOLDER, f"{name}.json")
            if os.path.exists(file):
                os.remove(file)
                logger.info(f"Template '{name}' deleted.")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete template '{name}': {e}")
            return False

    @staticmethod
    def seed_predefined_templates():
        """Seeds predefined templates if no templates exist."""
        try:
            existing_templates = TemplateController.get_templates()
            if not existing_templates:
                logger.info("No templates found. Seeding predefined templates...")
                for template in PREDEFINED_TEMPLATES:
                    TemplateController.save_template(template)
                return True
            return False
        except Exception as e:
            logger.error(f"Error during template seeding: {e}")
            return False
