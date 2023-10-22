################################################################################################################################
#   Filename:       tables.py
#   Summary:        A collection of generators for different LaTeX tables.
#
#   Description:    Generators used to create tables in the TeXBridge document buffer. 
#       Supported table types are:
#       - Key Value Table: A two-column table that uses all key-value pairs of it's provided data dictionary. 
#       - Dictionary List Table: A table that uses a list of dictionaries to form the table. Each dictionary represents a row
#           in the table. Keys form the columns and may be filtered.
#
#   Contributors:   Dr J. G-H-Cater
#   Version:        1.1.21102023
#
#   Dependencies:  
#       
#
#   ToDo:
#       - Finish writing dictionary_list_table()
#       - Compare dictionary_list_table() output against original
#       - Write some form of autotest for the table functions that could be added to github 
################################################################################################################################

from typing import TypedDict

# --- Key Value Table Generator ------------------------------------------------------------------------------------------------
# Constructs a simple two-column table from a dictionary, using the dictionary keys for the first column, and the associated 
# values for the second column. Table headers may be set in the table properties, defaulting to 'Key' and 'Value'
# 

# === Type Definitions ===

## Compulsory entires
class _KeyValueTableProperties(TypedDict):
    caption: str
    """Caption text shown under the table"""
    label: str
    """The label used to point to the table for referencing"""
    data: dict
    """The data plotted in the table"""


## Optional entires
class KeyValueTableProperties(_KeyValueTableProperties, total=False):
    """The datatype/dictionary structure expected by the key_value_table() generator function."""
    key_heading: str      
    """Heading for the key column (default: 'Key')"""
    value_heading: str
    """Heading for the value column (default: 'Value')"""


# === Generator ===

def key_value_table(key_value_properties: KeyValueTableProperties) -> str:
    """Constructs a simple two-column table. 

    Uses the dictionary keys for the first column, and the associated values for the second column.
    Table headers may be set in the table properties, defaulting to 'Key' and 'Value' respectively.

    Args:
        key_value_properties (KeyValueProperties): A dictionary containing all properties for the key value table.

    Returns:
        str: LaXeX code for the generated key value table, ready for insertion into a document.
    """

    # Set defaults for optional dictionary elements
    key_value_properties.setdefault("key_heading", "Key")
    key_value_properties.setdefault("value_heading", "Value")

    # Create opening LaTeX lines for table
    content = (
        "\\begin{table} [h]\n"
        "\t\\caption{\n\t\t%(caption)s\n\t}\n"
        "\t\\label{tb:%(label)s}\n"
        "\t\\centering\n"
        "\t\\begin{tabular}{lc}\n"
        "\t\t\\toprule\n"
        "\t\t\\textbf{%(key_heading)s} & \\textbf{%(value_heading)s} \\\\\n"
        "\t\t\\midrule\n"
    )  % {**key_value_properties}
    
    # Create LaTeX lines for table row contents
    for key, value in key_value_properties["data"].items():
        content += f"\t\t{key} & {value} \\\\\n"

    # Create closing LaTeX lines for table
    content += (
        "\t\t\\bottomrule\n"
        "\t\\end{tabular}\n"
        "\\end{table}\n"
    )
    
    return content


# --- Dictionary List Table Generator ------------------------------------------------------------------------------------------
# Constructs a multi column table from a list of dictionaries, using each dictionary as a row in the table. Table headers may be
# whitelisted, or all key values found in the first dictionary provided will be used.

# === Type Definitions ===

## Compulsory entires
class _DictionaryListTableProperties(TypedDict):
    caption: str
    """Caption text shown under the table."""
    label: str
    """The label used to point to the table for referencing."""
    data: list[dict]
    """The data to be plotted in the table in the form [{row 1 data},{row 2 data},...]."""

## Optional entires
class DictionaryListTableProperties(_DictionaryListTableProperties, total=False):
    """The datatype/dictionary structure expected by the dictionary_list_table() generator function."""
    key_whitelist: list
    """A list which, if provided, will filter which keys are used from the data row dictionaries. (Optional)"""

