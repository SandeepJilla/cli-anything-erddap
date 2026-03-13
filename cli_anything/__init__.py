"""PEP 420 namespace package for cli_anything."""
# PEP 420 namespace package declaration
__path__ = __import__('pkgutil').extend_path(__path__, __name__)
