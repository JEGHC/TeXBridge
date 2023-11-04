################################################################################################################################
#   Filename:       plots.py
#   Summary:        A collection of generators for different LaTeX plots.
#
#   Description:    Generators used to create plots in the TeXBridge document buffer. 
#       Supported table types are:
#       - Confusion Matrix: A plot generator that takes a list of m*lists of n*elements and makes an n*m confusion matrix.
#
#   Contributors:   Dr J. G-H-Cater
#   Version:        1.1.2023-11-04
#
#   Dependencies:  
#       - pgfplots (LaTeX)
#
#   ToDo:
#       - Write some form of auto-test for the plot functions that could be added to github pre-receive hooks.
################################################################################################################################

from typing import TypedDict

# --- Confusion matrix Generator -----------------------------------------------------------------------------------------------
# Constructs a simple confusion matrix from a list of lists, using each inner list as a row of predicted values. Predicted 
# values for the x-axis, while actual values form the y-axis.

# === Type Definitions ===

## Compulsory entries
class _ConfusionMatrixProperties(TypedDict):
    caption: str
    """Caption text shown under the plot"""
    label: str
    """The label used to point to the plot for referencing"""
    data: list[list]
    """The data plotted in the confusion matrix, of form [[row data],... columns ...]"""


## Optional entries
class ConfusionMatrixProperties(_ConfusionMatrixProperties, total=False):
    """The datatype/dictionary structure expected by the confusion_matrix() generator function."""
    axis_tick_labels: list
    """Headings used for both x- and y-axis ticks (since confusion matrices should match)"""
    x_axis_label: str
    """Label for x-axis of the plot (defaults to 'Predicted Class')"""
    y_axis_label: str
    """Label for y-axis of the plot (defaults to 'Actual Class')"""


# === Generator ===

def confusion_matrix(confusion_matrix_properties: ConfusionMatrixProperties) -> str:
    """Constructs a Confusion Matrix.

    Constructs a simple confusion matrix from a list of lists, using each inner list as a row (a full set of predicted classes
    for a given actual class value). Predicted values form the x-axis, while actual values form the y-axis.

    Args:
        confusion_matrix_properties (ConfusionMatrix): A dictionary containing all properties for the confusion matrix.

    Returns:
        str: LaXeX code for the generated confusion matrix plot, ready for insertion into a document.
    """

    # Calculate parameters for plot
    actual_class_count = len(confusion_matrix_properties["data"])
    predicted_class_count = max([len(l) for l in confusion_matrix_properties["data"]])
    max_class_value = max(max(confusion_matrix_properties["data"]))

    # Default properties for plot
    confusion_matrix_properties.setdefault("x_axis_label", "Predicted Class")
    confusion_matrix_properties.setdefault("y_axis_label", "Actual Class")
    # Manually set the default value here to appease PyLance assertion check:
    confusion_matrix_properties["axis_tick_labels"] = confusion_matrix_properties.get(
        "axis_tick_labels", list(range(1, max(predicted_class_count, actual_class_count) + 1))
    )

    # Create opening LaTeX lines for the confusion matrix
    content = (
        "\\begin{figure}[h]\n"
        "\t\\centering\n"
        "\t\\begin{tikzpicture}\n"
        "\t\t\\begin{axis}[\n"
        "\t\t\txlabel=%(x_axis_label)s,\n"
        "\t\t\tylabel=%(y_axis_label)s,\n"
    ) % {**confusion_matrix_properties}

    # Prepare the plot axis ticks
    content += (
        # Convert tick labels from list into comma separated string
        f"\t\t\txticklabels={{{', '.join(map(str,confusion_matrix_properties['axis_tick_labels']))}}},\n"
        # x-axis ticks
        f"\t\t\txtick={{0,..., {str(predicted_class_count - 1)}}},\n"
        "\t\t\txtick pos=right,\n"
        "\t\t\txlabel near ticks,\n"
        # y-axis ticks
        f"\t\t\tyticklabels={{{', '.join(map(str,confusion_matrix_properties['axis_tick_labels']))}}},\n"
        f"\t\t\tytick={{0,..., {str(actual_class_count - 1)}}},\n"
        "\t\t\tytick pos=left,\n"
    )

    # Create text color macro to change text to white or black depending on value for better contrast
    content += (
        "\t\t\ttick align=outside,\n"
        "\t\t\tenlargelimits=false,\n"
        "\t\t\tnodes near coords={\\pgfmathprintnumber\\pgfplotspointmeta\\,},\n"
        "\t\t\t% ---------------------------------------------------------------------\n"
        "\t\t\t%% show `nodes near coords' but adapt the style so that values\n"
        "\t\t\t%% above a threshold get another style\n"
        "\t\t\t% (adapted from <http://tex.stackexchange.com/a/141006/95441>)\n"
        "\t\t\t% #1: the THRESHOLD after which we switch to a special display.\n"
        "\t\t\tnodes near coords black white/.style={\n"
        "\t\t\t\t%% define the style of the nodes with 'small' values\n"
        "\t\t\t\tsmall value/.style={\n"
        "\t\t\t\t\tfont=\\footnotesize,\n"
        "\t\t\t\t\tyshift=-7pt,\n"
        "\t\t\t\t\ttext=black,\n"
        "\t\t\t\t},\n"
        "\t\t\t\t%% define the style of the nodes with 'large' values\n"
        "\t\t\t\tlarge value/.style={\n"
        "\t\t\t\t\tfont=\\footnotesize,\n"
        "\t\t\t\t\tyshift=-7pt,\n"
        "\t\t\t\t\ttext=white,\n"
        "\t\t\t\t},\n"
        "\t\t\t\tevery node near coord/.style={\n"
        "\t\t\t\t\tcheck for value/.code={\n"
        "\t\t\t\t\t\t\\pgfmathfloatifflags{\\pgfplotspointmeta}{-1}{\n"
        "\t\t\t\t\t\t\t% If meta=-1, make the node a coordinate\n"
        "\t\t\t\t\t\t\t% (which doesn't have text)\n"
        "\t\t\t\t\t\t\t\\pgfkeys{/tikz/coordinate}\n"
        "\t\t\t\t\t\t}{\n"
        "\t\t\t\t\t\t\t\\begingroup\n"
        "\t\t\t\t\t\t\t% this group is merely to switch to FPU locally.\n"
        "\t\t\t\t\t\t\t\\pgfkeys{/pgf/fpu}\n"
        "\t\t\t\t\t\t\t\\pgfmathparse{\\pgfplotspointmeta<#1}\n"
        "\t\t\t\t\t\t\t\\global\\let\\result=\\pgfmathresult\n"
        "\t\t\t\t\t\t\t\\endgroup\n"
        "\t\t\t\t\t\t\t%\n"
        "\t\t\t\t\t\t\t\\pgfmathfloatcreate{1}{1.0}{0}\n"
        "\t\t\t\t\t\t\t\\let\\ONE=\\pgfmathresult\n"
        "\t\t\t\t\t\t\t\\ifx\\result\\ONE\n"
        "\t\t\t\t\t\t\t\t%% our condition 'y < #1' is met.\n"
        "\t\t\t\t\t\t\t\t\\pgfkeysalso{/pgfplots/small value}\n"
        "\t\t\t\t\t\t\t\\else\n"
        "\t\t\t\t\t\t\t\t%% ok, proceed as usual.\n"
        "\t\t\t\t\t\t\t\t\\pgfkeysalso{/pgfplots/large value}\n"
        "\t\t\t\t\t\t\t\\fi\n"
        "\t\t\t\t\t\t}\n"
        "\t\t\t\t\t},\n"
        "\t\t\t\t\tcheck for value,\n"
        "\t\t\t\t},\n"
        "\t\t\t},\n"
        "\t\t\t%% assign a value to the new style which is the threshold at which\n"
        "\t\t\t% the two style `small value' or `large value' are used\n"
        f"\t\t\tnodes near coords black white={str(max_class_value)}/2,\n"
        "\t\t\t% Note this should be max/2\n"
        "\t\t\t% -----------------------------------------------------------------\n"
        "\t\t\t]\n"
    )

    # Create plot within figure
    content += (
        "\t\t\t\\addplot[\n"
        "\t\t\tmatrix plot,\n"
        f"\t\t\tmesh/cols={str(predicted_class_count)},\n"
        "\t\t\tpoint meta=explicit,draw=gray\n"
        "\t\t\t] table [meta=C] {\n"
        "\t\t\t\tx y C\n"
    )

    # Plot the data
    for actual_id, actual_list in enumerate(confusion_matrix_properties["data"]):
        predicted_id = 0

        for predicted_id, cell_value in enumerate(actual_list):
            content += "\t\t\t\t" + str(predicted_id) + " " + str(actual_id) + " " + str(cell_value) + "\n"

        while predicted_id < predicted_class_count - 1:
            predicted_id += 1
            content += "\t\t\t\t" + str(predicted_id) + " " + str(actual_id) + " 0\n"

        content += "\t\t\t\t\n"

    # Close the plot and figure with captions
    content += (
        "\t\t\t};\n"
        "\t\t\\end{axis}\n"
        "\t\\end{tikzpicture}\n"
        "\t\\caption{\n\t\t%(caption)s\n\t}\n" \
        "\t\\label{%(label)s}\n"
        "\\end{figure}\n"
    ) % {**confusion_matrix_properties}

    # Don't forget that Predicted class count is now maximal. So you may need to handle non-square data.
    return content

