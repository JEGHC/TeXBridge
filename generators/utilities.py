################################################################################################################################
#   Filename:       utilities.py
#   Summary:        A collection of utility generators for special cases or error handling.
#
#   Description:    Generators used to create custom LaTeX in the TeXBridge document buffer. 
#       Supported table types are:
#       - Blank: An empty generator, to allow clean removal of the placeholder.
#       - Replace: A generator that simply replaces the placeholder with the passed text. Text could be LaTeX lines.
#       - Error Message: A generator that creates a formatted error message to place into the document buffer.
#
#   Contributors:   Dr J. G-H-Cater
#   Version:        1.1.2023-11-04
#
#   Dependencies:  
#       - xcolor (LaTeX)
#
#   ToDo:
#       - Write some form of auto-test for the generator functions that could be added to github pre-receive hooks.
################################################################################################################################

from typing import TypedDict


# --- Blank Generator ----------------------------------------------------------------------------------------------------------
# A generator that swaps a blank string into the buffer, to enable simple removal of generator placeholders. 

# === Generator ===

def blank(_: dict[None,None] = {}) -> str:
    """A generator that returns a blank string, to enable simple removal of generator placeholders.

    Args:
        _ (dict[None,None], optional): An empty dictionary, to ensure that the generator meets the interface requirements. \
            Defaults to {}.

    Returns:
        str: A blank string ("") to go in the placeholders place, ready for insertion into a document.
    """
    return ""


# --- Replace Generator --------------------------------------------------------------------------------------------------------
# The generator placeholder syntax is different to replacement placeholders. This generator allows the user to perform a 
# standard replacement on a generator placeholder. It simply swaps the passed string into the buffer.

# === Type Definitions ===

## Compulsory entires
class ReplacementProperties(TypedDict):
    """The datatype/dictionary structure expected by the replace() generator function."""
    text: str
    """The string to replace the generator placeholder with."""


# === Generator ===

def replace(replacement_properties: ReplacementProperties) -> str:
    """A generator that returns the passed string, enabling replacement of generator placeholders.

    The generator placeholder syntax is different to replacement placeholders. This generator allows the user to perform a 
    standard replacement on a generator placeholder. It simply swaps the passed string into the buffer.

    Args:
        replacement_properties (ReplacementProperties): A dictionary of the form {"text": str}.

    Returns:
        str: The text block that will replace the placeholder, ready for insertion into a document.
    """
    return replacement_properties["text"]


# --- Error Message ------------------------------------------------------------------------------------------------------------
# Constructs an error message block, with a layout and clear Error keyword to draw attention.

# === Type Definitions ===

## Compulsory entires
class ErrorProperties(TypedDict):
    """The datatype/dictionary structure expected by the error_message() generator function."""
    message: str
    """The error message you wish to include in the document. It will be prepended with 'ERROR: '."""


# === Generator ===

def error_message(error_message_properties: ErrorProperties) -> str:
    """Constructs an error message block, with a layout and clear Error keyword to draw attention.

    Args:
        error_message_properties (ErrorProperties): A dictionary of the form {"message": str} used to create the error message.

    Returns:
        str: LaXeX code for the generated error message, ready for insertion into a document.
    """
    # Generate the error message content using a description block
    content = (
        "\\begin{description}\n"
        "\t\\item[\\color{red}{ERROR:}] %(message)s\n"
        "\\end{description}"
    ) % {**error_message_properties}

    return content
