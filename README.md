# autoinit

[![Tests](https://github.com/oversider-kosma/autoinit/actions/workflows/test.yml/badge.svg?branch=master)](https://github.com/oversider-kosma/autoinit/actions/workflows/test.yml)

##  What
A small Python decorator for automatic initialization of instance attributes.

## How

```bash
pip install autoinit
```

**Requirements:** Python 3.11+

Tested with CPython 3.11–3.15 and PyPy 3.11–3.12.


### Usage

```python
import autoinit

@autoinit
class Example:
    def __init__(self, a, b, c=42):
        print("Custom initialization logic")

instance = Example(1, 2)

print(instance.__dict__)
# {'a': 1, 'b': 2, 'c': 42}
```

The decorator assigns constructor arguments to instance attributes before calling `__init__`.

You can also decorate the `__init__` method directly:

```python
from autoinit import autoinit #same as `import autoinit`

class Example:
    @autoinit
    def __init__(self, a, b=42):
        self.result = a + b
```

Both forms are equivalent.

### Options

#### `exclude`

Skip selected attributes.

```python
@autoinit(exclude="internal")
class Example:
    def __init__(self, name, internal):
        ...
```

You can exclude multiple attributes:

```python
@autoinit(exclude=["internal", "temporary"])
```

Default: `[]`.

#### `no_warn`

Suppress the warning when decorating a function other than `__init__`.
(Handy for decorating a helper method called from `__init__`, rather than `__init__` itself.)
```python
@autoinit(no_warn=True)
def initialize(self, value):
    ...
```

Default: `False`.

#### `reverse`

Call the original method before assigning attributes.

```python
@autoinit(reverse=True)
def __init__(self, value):
    ...
```

Default: `False`.

## Why?

A long list of basic assignments in `__init__` is both common and tedious.

```python
class Record:
    def __init__(self, x, y, z, description=""):
        self.x = x
        self.y = y
        self.z = z
        self.u = u
        self.v = v
        self.dt = dt or datetime.now(
        self.description = description
```
 
 Dataclasses don't make it much more fun either, mainly because you still can't declare multiple attributes all at once on a single line.


With `autoinit`, the assignments are automatic:

```python
class Record:
    @autoinit
    def __init__(self, x, y, z, u, v, description=""):
        pass
```

And you can still use the constructor body for custom initialization:

```python
from datetime import datetime

class Record:
    @autoinit
    def __init__(self, x, y, timestamp=None):
        self.timestamp = self.timestamp or datetime.now()
```
<br>
`autoinit` is intentionally small. It does not replace dataclasses or attempt to provide a general-purpose data model.