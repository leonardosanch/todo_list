class TodoAppException(Exception):
    """Excepción base para la aplicación"""

    def __init__(self, message: str = "Error en la aplicación"):
        self.message = message
        super().__init__(self.message)


class NotFoundException(TodoAppException):
    """Recurso no encontrado"""

    def __init__(self, resource: str = "Recurso", resource_id: int = None):
        message = f"{resource} no encontrado"
        if resource_id:
            message += f" con ID: {resource_id}"
        super().__init__(message)


class ValidationException(TodoAppException):
    """Error de validación de datos"""

    def __init__(self, message: str = "Error de validación"):
        super().__init__(message)


class DuplicateException(TodoAppException):
    """Recurso duplicado"""

    def __init__(self, resource: str = "Recurso"):
        message = f"{resource} ya existe"
        super().__init__(message)


class UnauthorizedException(TodoAppException):
    """Usuario no autorizado"""

    def __init__(self, message: str = "No autorizado"):
        super().__init__(message)


class ForbiddenException(TodoAppException):
    """Acceso prohibido"""

    def __init__(self, message: str = "Acceso prohibido"):
        super().__init__(message)


class DatabaseException(TodoAppException):
    """Error de base de datos"""

    def __init__(self, message: str = "Error en la base de datos"):
        super().__init__(message)
