__all__ = ['input', 'uinput', 'input_event_codes', 'structs']
try:
    from .generated import input, uinput, input_event_codes, structs
except ImportError:
    from .defaults import input, uinput, input_event_codes, structs
