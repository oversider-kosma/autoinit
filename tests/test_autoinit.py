# pylint: disable=no-member, unused-variable, too-few-public-methods, invalid-name, unused-argument
# pylint: disable=missing-class-docstring, missing-function-docstring, missing-module-docstring

import warnings
from concurrent.futures import ThreadPoolExecutor

import pytest

from autoinit import AutoinitWarning, autoinit


def class_with_deco_builder():
    @autoinit
    class C:
        def __init__(self, a, b="default value"):
            self.c = "in init value"

    return C


def class_with_decorated_method_builder():
    class C:
        @autoinit
        def __init__(self, a, b="default value"):
            self.c = "in init value"

    return C


def test_classdecorator():
    C = class_with_deco_builder()
    inst = C(1)
    assert inst.a == 1
    assert inst.b == "default value"
    assert inst.c == "in init value"


def test_methoddecorator():
    C = class_with_decorated_method_builder()
    inst = C(1)
    assert inst.a == 1
    assert inst.b == "default value"
    assert inst.c == "in init value"


def test_warning_is_thrown():
    with pytest.warns(AutoinitWarning):

        class C:
            @autoinit
            def not_init(self, a, b="default value"):
                self.c = "in init value"  # pylint: disable=attribute-defined-outside-init


def test_warning_suppression():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")

        class C:
            @autoinit(no_warn=True)
            def not_init(self, a, b="default value"):
                self.c = "in init value"  # pylint: disable=attribute-defined-outside-init

    assert not caught


def test_exception():
    with pytest.raises(ValueError):
        autoinit(reverse=False)(7)


def test_noreverse():
    class C:
        @autoinit
        def __init__(self, a, b=2):
            assert self.b == 2

    assert C(1).a == 1


def test_reverse():
    class C:
        @autoinit(reverse=True)
        def __init__(self, a, b=2):
            assert not hasattr(self, "a")
            assert not hasattr(self, "b")

    inst = C(1)
    assert inst.a == 1
    assert inst.b == 2


def test_init_noargs():
    @autoinit
    class C:
        def __init__(self):
            self.q = 5

    assert C().q == 5


def test_exclude_one():
    class C:
        @autoinit(exclude="b")
        def __init__(self, a, b, c):
            pass

    inst = C(1, 2, 3)
    assert inst.a == 1
    assert not hasattr(inst, "b")
    assert inst.c == 3


def test_exclude_many():
    @autoinit(exclude=["b", "c"])
    class C:
        def __init__(self, a, b, c):
            assert self.a == a
            assert not hasattr(self, "b")
            assert not hasattr(self, "c")

    inst = C(1, 2, 3)
    assert inst.a == 1
    assert not hasattr(inst, "b")
    assert not hasattr(inst, "c")


def test_slots():
    @autoinit
    class C:
        __slots__ = ["a", "b"]

        def __init__(self, a, b):
            pass

    inst = C(1, 2)
    assert inst.a == 1 and inst.b == 2


def test_slots_raises():
    with pytest.raises(AttributeError):

        @autoinit
        class C:
            __slots__ = ["a", "b"]

            def __init__(self, a, b, c=3):
                pass

        C(1, 2)


def test_slots_excluded_not_raises():
    @autoinit(exclude="c")
    class C:
        __slots__ = ["a", "b"]

        def __init__(self, a, b, c=3):
            pass

    inst = C(1, 2)
    assert not hasattr(inst, "c")


def test_kwargs():
    def foo_func():
        pass

    @autoinit
    class C:
        def __init__(self, a, some_callback):
            pass

    inst = C(1, some_callback=foo_func)
    assert inst.some_callback == foo_func  # pylint: disable=comparison-with-callable


def test_import_module_as_func():
    import autoinit as autoinit_module  # noqa: PLC0415

    @autoinit_module
    class C:
        def __init__(self, a):
            pass

    assert C(1).a == 1


def test_partial_positional_defaults():
    class C:
        @autoinit
        def __init__(self, a, b=2, c=3):
            pass

    inst = C(1, 5)
    assert (inst.a, inst.b, inst.c) == (1, 5, 3)


def test_invalid_arguments_do_not_assign_attributes():
    class C:
        @autoinit
        def __init__(self, a, b=2):
            pass

    instance = C.__new__(C)

    with pytest.raises(TypeError):
        C.__init__(instance, 1, a=5)  # pylint: disable=redundant-keyword-arg

    assert not hasattr(instance, "a")
    assert not hasattr(instance, "b")


def test_missing_argument_does_not_assign_attributes():
    class C:
        @autoinit
        def __init__(self, a, b):
            pass

    instance = C.__new__(C)

    with pytest.raises(TypeError):
        C.__init__(instance, 1)  # pylint: disable=no-value-for-parameter

    assert not hasattr(instance, "a")


def test_unexpected_keyword_does_not_assign_attributes():
    class C:
        @autoinit
        def __init__(self, a):
            pass

    instance = C.__new__(C)

    with pytest.raises(TypeError):
        C.__init__(instance, 1, unknown=2)  # pylint: disable=unexpected-keyword-arg

    assert not hasattr(instance, "a")


def test_double_method_decoration():
    calls = []

    class C:
        @autoinit
        @autoinit
        def __init__(self, a):
            calls.append(1)

    inst = C(42)

    assert inst.a == 42
    assert calls == [1]


def test_class_decoration_of_decorated_method():
    calls = []

    @autoinit
    class C:
        @autoinit
        def __init__(self, a):
            calls.append(1)

    inst = C(42)

    assert inst.a == 42
    assert calls == [1]


def test_concurrent_initialization():
    class Example:
        @autoinit
        def __init__(self, value, label="default"):
            pass

    def create_instance(index):
        instance = Example(index, str(index))
        assert instance.value == index
        assert instance.label == str(index)
        return instance

    with ThreadPoolExecutor(max_workers=16) as executor:
        instances = list(executor.map(create_instance, range(1000)))

    assert len(instances) == 1000
    assert len({id(instance) for instance in instances}) == 1000


def test_concurrent_initialization_with_exclude():
    class Example:
        @autoinit(exclude=["ignored"])
        def __init__(self, value, ignored):
            pass

    def create_instance(index):
        instance = Example(index, index)
        assert instance.value == index
        assert not hasattr(instance, "ignored")

    with ThreadPoolExecutor(max_workers=16) as executor:
        list(executor.map(create_instance, range(1000)))


def test_exclude_configuration_is_immutable():
    excluded = ["ignored"]

    class Example:
        @autoinit(exclude=excluded)
        def __init__(self, value, ignored):
            pass

    excluded.clear()

    instance = Example(1, 2)

    assert instance.value == 1
    assert not hasattr(instance, "ignored")
