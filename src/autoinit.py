"""Automatically assign __init__ arguments to instance attributes."""

import sys
from functools import wraps as _wraps
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _version
from inspect import isclass as _isclass
from inspect import isfunction as _isfunction
from inspect import signature as _signature
from warnings import warn as _warn

try:
    __version__ = _version("autoinit")
except PackageNotFoundError:
    __version__ = "0.0.0-dev"


class AutoinitWarning(UserWarning, ValueError):
    """Warning raised when autoinit decorates a non-__init__ function."""


def autoinit(*decoargs, **decokwargs):
    """
    Decorator for automatic initialization instance attributes:
        import autoinit
        class X:
            @autoinit
            def __init__(self, a, b=10):
                pass

    is equivalent to
        class X:
            def __init__(self, a, b=10):
                self.a = a
                self.b = b

    Can be equally applied to both the __init__ method and the entire class.

    Options:
        exclude: str | Iterable[str]
                 skip specified attributes
                 default: []

        no_warn: bool
                 do not warn when decorator applied to not __init__,
                 default: False

        reverse: bool
                 call wrapped method before the assignment
                 default: False
    """
    reverse = decokwargs.get("reverse", False)
    no_warn = decokwargs.get("no_warn", False)
    exclude = decokwargs.get("exclude", [])

    exclude = (exclude,) if isinstance(exclude, str) else tuple(exclude)

    def inner_decorator(init_or_class):
        if _isclass(init_or_class):
            func = init_or_class.__init__
        elif _isfunction(init_or_class):
            func = init_or_class
        else:
            raise ValueError(
                "autoinit decorator should be applied to class or its __init__ method"
            )

        if getattr(func, "__autoinit__", False):
            return init_or_class

        if (
            func.__name__ != "__init__" or func.__code__.co_name != "__init__"
        ) and not no_warn:
            _warn(
                AutoinitWarning(
                    "autoinit decorator intended to be applied only to __init__"
                    " method (use autoinit(no_warn=True) to suppress this warning)"
                ),
                stacklevel=2,
            )

        args_names = func.__code__.co_varnames[1 : func.__code__.co_argcount]

        @_wraps(func)
        def inner(self, *args, **kwargs):
            if reverse:
                func(self, *args, **kwargs)

            args_vals = args[:]
            if func.__defaults__:
                args_vals += func.__defaults__[len(args) - len(args_names) :]

            all_kwargs = dict(zip(args_names, args_vals, strict=False))
            all_kwargs.update(kwargs)

            if not reverse:
                _signature(func).bind(self, *args, **kwargs)

            for key, val in all_kwargs.items():
                if key not in exclude:
                    setattr(self, key, val)

            if not reverse:
                func(self, *args, **kwargs)

        inner.__autoinit__ = True

        if _isclass(init_or_class):
            init_or_class.__init__ = inner
            return init_or_class
        return inner

    if decoargs and (_isfunction(decoargs[0]) or _isclass(decoargs[0])):
        return inner_decorator(decoargs[0])
    return inner_decorator


_MODULE = sys.modules[__name__]


class _Module(type(_MODULE)):
    def __init__(self, name, doc=None):
        super().__init__(name, doc)
        for attr_name in dir(_MODULE):
            setattr(self, attr_name, getattr(_MODULE, attr_name))

    def __call__(self, *decoargs, **decokwargs):
        return autoinit(*decoargs, **decokwargs)

    __doc__ = autoinit.__doc__


_MODULE.__class__ = _Module
# so `import autoinit` now works as `from autoinit import autoinit`

del _Module
