# Import all the models, so that Base has them before being
# imported by Alembic
from app.models.model_base import Base  # noqa
from app.models.model_user import User  # noqa
from app.models.model_form import Form  # noqa
from app.models.model_form_student import FormStudent  # noqa
