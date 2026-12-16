# Changelog

All notable changes to this package will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/en/1.0.0/)
and this project adheres to [Semantic Versioning](http://semver.org/spec/v2.0.0.html).

## [Version 2.0.1](https://github.com/oversider-kosma/autoinit/releases/tag/v2.0.1) - 2026-12-16

### Fixed
- Fix typos and grammar in documentation.

## [Version 2.0.0](https://github.com/oversider-kosma/autoinit/releases/tag/v2.0.0) - 2026-12-16

### Changed
- Require Python 3.11 or newer.
- Validate `__init__` arguments before assigning instance attributes.

### Removed
- Python 2 compatibility.

### Fixed
- Correctly handle inherited and dynamic `__slots__`.
- Prevent redundant decoration of already decorated initializers.
- Correctly handle positional arguments and default values.

## [Version 1.1.1](https://github.com/oversider-kosma/autoinit/releases/tag/autoinit-v1.1.1) - 2023-03-24

### Added
- The module itself is now a callable object, which allows now to do `import autoinit` as alternative to  `from autoinit import autoinit`

### Fixed
- Fixed bug with processing kwargs arguments.

## [Version 1.0.0](https://github.com/oversider-kosma/autoinit/releases/tag/autoinit-v1.0.0) - 2020-03-09

### Added
- Initial release of `autoinit` library.
