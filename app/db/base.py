# Importar la base y todos los modelos para que SQLAlchemy los registre
from app.db.models import Base, Usuario, ListaTarea, Tarea

# Exportar para facilitar imports
__all__ = ["Base", "Usuario", "ListaTarea", "Tarea"]
