# server/decorators/singleton_decorator.py
from functools import wraps


def singleton(cls):
    """
    Decorador singleton que preserva los hints de tipo y la documentación.
    """
    instances = {}

    @wraps(cls)
    def wrapper(*args, **kwargs):
        key = (cls, args, tuple(sorted(kwargs.items())))
        if key not in instances:
            instances[key] = cls(*args, **kwargs)
        return instances[key]

    return wrapper
