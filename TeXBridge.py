################################################################################################################################
#   Filename:       TeXBridge.py
#   Summary:        
#   Description:    
#
#   Contributors:   Dr J. G-H-Cater
#   Version:        1.1.21102023
#
#   Dependencies:   
#
#   ToDo:
#       - Add DocStrings and DocTest to all functions
#       - Either:
#           - Add Generator Header functions to ensure that the correct LaTeX libraries are placed in the header.
#           - Or add dependencies to readme to ensure that people know what needs to be in their header file.
#           - If latter - maybe make a generator that puts all dependencies in for lazy use.
#       - Break complex generators out to separate folder/file.
################################################################################################################################

from pathlib import Path
from typing import TypedDict
import os, re

# === Functional Toolkit =======================================================================================================

class TeXBridgePathError(Exception):
    """Raise error for cases where file paths given were unsuitable for some reason."""
    def __init__(
            self, 
            TeXBridge: 'TeXBridge', 
            path: str, 
            message: str = "Path used is invalid/not allowed in this situation.", 
            *args: object
        ) -> None:

        self.message = message + "\n\tPath: " + path
        TeXBridge.cache_log_msg(self.message)
        TeXBridge.save_log_cache()
        super().__init__(self.message, *args)

# === Complex Element Generators ===============================================================================================

class GeneralElementProperties(TypedDict):
    caption: str
    element_id: str

# --- Key Value Table Generator ------------------------------------------------------------------------------------------------

class KeyValueTableDict(TypedDict):
    key_label: str
    value_label: str
    table_properties: GeneralElementProperties
    table_data: dict

def Complex_Key_Value_Table(key_value_table_dict: KeyValueTableDict) -> str:
    # Table header entry
    content = "\\begin{table} [h]\n" \
        "\t\\caption{" + key_value_table_dict["table_properties"]["caption"] + "}\n" \
        "\t\\label{tb:" + key_value_table_dict["table_properties"]["element_id"] + "}\n" \
        "\t\\centering\n" \
        "\t\\begin{tabular}{lc}\n" \
        "\t\t\\toprule\n" \
        "\t\t\\textbf{" + key_value_table_dict["key_label"] + "} & \\textbf{" + key_value_table_dict["value_label"] + "} \t\\\\ \n" \
        "\t\t\\midrule\n"

    # Table contents
    for item in key_value_table_dict["table_data"]:
        content += "\t\t" + str(item) + "\t& " + str(key_value_table_dict["table_data"][item]) + " \t\\\\\n"

    # Table footer entry
    content += "\t\t\\bottomrule\n" \
        "\t\\end{tabular}\n" \
        "\\end{table}\n"
    
    return content

# --- List Table Generator -----------------------------------------------------------------------------------------------------

class ListTableDict(TypedDict):
    table_properties: GeneralElementProperties
    table_keys: list
    table_data: list[dict]

def Complex_List_Table(list_table_dict: ListTableDict) -> str:
    # Table config entry
    content = "\\begin{table} [h]\n" \
        "\t\\caption{\n\t\t" + list_table_dict["table_properties"]["caption"] + "\n\t}\n" \
        "\t\\label{tb:" + list_table_dict["table_properties"]["element_id"] + "}\n" \
        "\t\\centering\n"    
    content += "\t\\begin{tabular}{" + "c"*len(list_table_dict["table_data"][0]) + "}\n" \
        "\t\t\\toprule\n"

    # Table Header
    content += "\t\t\\textbf{"
    for i, key in enumerate(list_table_dict["table_keys"]):
        if i > 0:
            content += " & \\textbf{"
        content += key + "}"
    content += " \\\\\n" \
        "\t\t\\midrule\n"

    # Table content
    for item in list_table_dict["table_data"]:
        content += "\t\t"
        for i, key in enumerate(list_table_dict["table_keys"]):
            if i > 0:
                content += " & "

            if key in item:
                content += str(item[key])
        content += " \\\\\n"

    # Closing table content
    content += "\t\t\\bottomrule\n" \
        "\t\\end{tabular}\n" \
        "\\end{table}\n"
    
    return content

# --- Confusion Matrix Generator -----------------------------------------------------------------------------------------------

class ConfusionMatrixDict(TypedDict): 
    figure_properties: GeneralElementProperties
    confusion_matrix: list[list[int]]

def Complex_Confusion_Matrix(confusion_matrix_dict: ConfusionMatrixDict) -> str:
    # Calculate parameters for plot
    actual_class_count = len(confusion_matrix_dict["confusion_matrix"])
    predicted_class_count = len(confusion_matrix_dict["confusion_matrix"][0])
    max_class_value = max(max(confusion_matrix_dict["confusion_matrix"]))

    # open figure
    content = "\\begin{figure}[h]\n" \
        "\t\\centering\n" \
        "\t\\begin{tikzpicture}\n" \
        "\t\t\\begin{axis}[\n" \
        "\t\t\txlabel=Predicted Class,\n" \
        "\t\t\tylabel=Actual Class,\n"

    # xtick settings
    content += "\t\t\txticklabels={" + str(list(range(1,predicted_class_count+1))).strip("[]") + "},\n" \
        "\t\t\txtick={0,...," + str(predicted_class_count - 1) + "},\n" \
        "\t\t\txtick pos=right,\n" \
        "\t\t\txlabel near ticks,\n"
    
    # ytick settings
    content += "\t\t\tyticklabels={" + str(list(range(1,actual_class_count+1))).strip("[]") + "},\n" \
        "\t\t\tytick={0,...," + str(actual_class_count - 1) + "},\n" \
        "\t\t\tytick pos=left,\n"
    
    # remaining settings and text color macro
    content += "\t\t\ttick align=outside,\n" \
        "\t\t\tenlargelimits=false,\n" \
        "\t\t\tnodes near coords={\\pgfmathprintnumber\\pgfplotspointmeta\\,},\n" \
        "\t\t\t% ---------------------------------------------------------------------\n" \
        "\t\t\t% show `nodes near coords' but adapt the style so that values\n" \
        "\t\t\t% above a threshold get another style\n" \
        "\t\t\t% (adapted from <http://tex.stackexchange.com/a/141006/95441>)\n" \
        "\t\t\t% #1: the THRESHOLD after which we switch to a special display.\n" \
        "\t\t\tnodes near coords black white/.style={\n" \
        "\t\t\t\t% define the style of the nodes with 'small' values\n" \
        "\t\t\t\tsmall value/.style={\n" \
        "\t\t\t\t\tfont=\\footnotesize,\n" \
        "\t\t\t\t\tyshift=-7pt,\n" \
        "\t\t\t\t\ttext=black,\n" \
        "\t\t\t\t},\n" \
        "\t\t\t\t% define the style of the nodes with 'large' values\n" \
        "\t\t\t\tlarge value/.style={\n" \
        "\t\t\t\t\tfont=\\footnotesize,\n" \
        "\t\t\t\t\tyshift=-7pt,\n" \
        "\t\t\t\t\ttext=white,\n" \
        "\t\t\t\t},\n" \
        "\t\t\t\tevery node near coord/.style={\n" \
        "\t\t\t\t\tcheck for value/.code={\n" \
        "\t\t\t\t\t\t\\pgfmathfloatifflags{\\pgfplotspointmeta}{-1}{\n" \
        "\t\t\t\t\t\t\t% If meta=-1, make the node a coordinate\n" \
        "\t\t\t\t\t\t\t% (which doesn't have text)\n" \
        "\t\t\t\t\t\t\t\\pgfkeys{/tikz/coordinate}\n" \
        "\t\t\t\t\t\t}{\n" \
        "\t\t\t\t\t\t\t\\begingroup\n" \
        "\t\t\t\t\t\t\t% this group is merely to switch to FPU locally.\n" \
        "\t\t\t\t\t\t\t\\pgfkeys{/pgf/fpu}\n" \
        "\t\t\t\t\t\t\t\\pgfmathparse{\\pgfplotspointmeta<#1}\n" \
        "\t\t\t\t\t\t\t\\global\\let\\result=\\pgfmathresult\n" \
        "\t\t\t\t\t\t\t\\endgroup\n" \
        "\t\t\t\t\t\t\t%\n" \
        "\t\t\t\t\t\t\t\\pgfmathfloatcreate{1}{1.0}{0}\n" \
        "\t\t\t\t\t\t\t\\let\\ONE=\\pgfmathresult\n" \
        "\t\t\t\t\t\t\t\\ifx\\result\\ONE\n" \
        "\t\t\t\t\t\t\t\t% our condition 'y < #1' is met.\n" \
        "\t\t\t\t\t\t\t\t\\pgfkeysalso{/pgfplots/small value}\n" \
        "\t\t\t\t\t\t\t\\else\n" \
        "\t\t\t\t\t\t\t\t% ok, proceed as usual.\n" \
        "\t\t\t\t\t\t\t\t\\pgfkeysalso{/pgfplots/large value}\n" \
        "\t\t\t\t\t\t\t\\fi\n" \
        "\t\t\t\t\t\t}\n" \
        "\t\t\t\t\t},\n" \
        "\t\t\t\t\tcheck for value,\n" \
        "\t\t\t\t},\n" \
        "\t\t\t},\n" \
        "\t\t\t% asign a value to the new style which is the threshold at which\n" \
        "\t\t\t% the two style `small value' or `large value' are used\n" \
        "\t\t\tnodes near coords black white=" + str(max_class_value) + "/2,    % changed\n" \
        "\t\t\t% Note this should be max/2\n" \
        "\t\t\t% -----------------------------------------------------------------\n" \
        "\t\t\t]\n"
    
    # open plot
    content += "\t\t\t\\addplot[\n" \
        "\t\t\tmatrix plot,\n" \
        "\t\t\tmesh/cols=" + str(predicted_class_count) + ",\n" \
        "\t\t\tpoint meta=explicit,draw=gray\n" \
        "\t\t\t] table [meta=C] {\n" \
        "\t\t\t\tx y C\n"

    # plot data
    for a, actual_class in enumerate(confusion_matrix_dict["confusion_matrix"]):
        for p, predicted_class_count in enumerate(actual_class):
            content += "\t\t\t\t" + str(p) + " " + str(a) + " " + str(predicted_class_count) + "\n"
        content += "\n"

    # close plot
    content += "\t\t\t};\n" \
        "\t\t\\end{axis}\n" \
        "\t\\end{tikzpicture}\n"
        
    # add caption and label
    content += "\t\caption{\n\t\t" + confusion_matrix_dict["figure_properties"]["caption"] + "\n\t}\n" \
        "\t\\label{plt:" + confusion_matrix_dict["figure_properties"]["element_id"] + "}\n"
    
    # close figure
    content += "\\end{figure}\n"

    # return generated string
    return content

# --- Error Message ------------------------------------------------------------------------------------------------------------

class ErrorMessageDict(TypedDict):
    message: str

def Complex_Error_Message(error_message_dict: ErrorMessageDict) -> str:
    content = "\\begin{description}\n" \
	    "\t\\item[\color{red}{Error:}] " + error_message_dict["message"] + "\n" \
        "\\end{description}\n"
    return content

def Complex_Blank(_: dict) -> str:
    return ""

# === Main TeXBridge Class =====================================================================================================

class TeXBridge:
    template_folder: str
    temp_folder: str
    document_buffer: str
    debug_mode: bool
    log_cache: str = ""
    

    def __init__(
            self, 
            template_folder: str = "./templates/", 
            temp_folder: str = "./temp/TeXBridge/", 
            debug_mode: bool = True, 
            preload_document_buffer: str = ""
        ) -> None:

        # Instantiate internal parameters
        self.debug_mode = debug_mode
        self.document_buffer = preload_document_buffer
        
        # Create log cache for debugging use
        self.cache_log_msg("Info: Instantiated TeXBridge with following settings:")
        self.cache_log_msg("      debug_mode:", self.debug_mode)
        self.cache_log_msg("      temp_folder:", temp_folder)
        self.cache_log_msg("      template_folder:", template_folder)
        self.cache_log_msg("      document_buffer:", self.document_buffer)
        
        # Report error if Template folder is missing
        if not Path(template_folder).exists():
            raise TeXBridgePathError(
                self,
                template_folder, 
                "Error: Template folder does not appear to exist. Please check that you are pointing to the correct location:"
            )
        self.template_folder = template_folder
        
        # Create Temp folder if missing.
        if not Path(temp_folder).exists():
            self.cache_log_msg("Info: Creating temp folder at", temp_folder)
            os.makedirs(Path(temp_folder).as_posix())
        self.temp_folder = temp_folder
        return
    

    def cache_log_msg(self, *msg) -> None:
        # Initialise empty log message
        message: str = ""

        # Generate message from msg arguments. Add spaces and newline, convert elements to str.
        for i, msg_part in enumerate(msg):
            if i > 0:
                message += " "
            message += str(msg_part)

        # Add message to log_cache
        self.log_cache += message + "\n"

        # If debug_mode, echo message to terminal
        if self.debug_mode:
            print(message)

        return


    def save_log_cache(self, filename: str | None = None) -> None:
        # Default saving to temp_folder/run.log
        if filename is None:
            filename = self.temp_folder + "run.log"

        print("Info: Saving log file at", filename)

        # Write buffer to file
        with open(filename, "w") as log_file:
            log_file.write(self.log_cache)
        return
        

    def add_template(self, template_name, replacement_dict: dict = {}, auto_parse: bool = True) -> None:
        # Check if template of given name exists in template_folder.
        if not Path(self.template_folder + template_name).exists():
            # If not... save document buffer to file 
            self.cache_log_msg("Warn: Unable to continue, saving current document buffer to",  self.temp_folder+"snapshot.tex")
            self.save_buffer(self.temp_folder+"snapshot.tex")

            # Raise error
            raise TeXBridgePathError(
                self,
                self.template_folder + template_name, 
                "Error: Specified template does not appear to exist in the template folder. Please check that you are pointing to the correct file:"
            )

        # Load template of given name into temporary buffer.
        with open(self.template_folder + template_name) as template_file:
            temp_buffer: str = template_file.read()

        # Parse the temporary buffer with replacement dict. and add to document buffer
        if auto_parse:
            self.document_buffer += self.parse_simple(replacement_dict, temp_buffer)
        else:
            self.document_buffer += temp_buffer
        return


    def parse_simple(self, replacement_dict: dict, buffer: str | None = None) -> str:
        # Default to work on self.document_buffer unless told otherwise
        if buffer is None:
            buffer = self.document_buffer

        # Search buffer for placeholders denoted with "<XXX>" syntax.
        # Converts to sets to remove duplicate entries
        # Regex: Searches for <XXX> pattern, while excluding <<XXX>> patterns
        placeholders = set(re.findall(r"(?<!<)<[\w\s]*>(?!>)", buffer))

        # Step through each placeholder and replace using the replacement dictionary where available
        for placeholder in placeholders:
            if placeholder.strip("<>") in replacement_dict:
                buffer = buffer.replace(placeholder, replacement_dict[placeholder.strip("<>")])
            else:
                # Record if placeholder is not found in dictionary
                self.cache_log_msg("Warn: Placeholder", placeholder.strip("<>"), "not found in provided replacement dictionary.")

        # Return buffer with placeholders replaced
        return buffer


    def parse_complex(self, placeholder: str, complex_constructor, complex_dict, buffer: str | None = None) -> str:
        # Default to work on self.document_buffer unless told otherwise
        if buffer is None:
            buffer = self.document_buffer

        # Run complex constructor to generate the LaTeX to insert.
        content = complex_constructor(complex_dict)

        # Replace all instances of the placeholder with the the constructed content.
        buffer = buffer.replace("<<" + placeholder + ">>", content)

        # Return buffer with placeholder replaced
        return buffer


    def save_buffer(self, tex_file_name: str | None = None) -> None:
        # Default saving to temp_folder/buffer.tex
        if tex_file_name is None:
            tex_file_name = self.temp_folder + "buffer.tex"

        self.cache_log_msg("Info: Saving to", tex_file_name)

        # Write buffer to file
        with open(tex_file_name, "w") as buffer_file:
            buffer_file.write(self.document_buffer)
        return
    

    def compile(self, output_file: str | None = None) -> None:
        # Default saving to temp_folder/output.pdf
        if output_file is None:
            output_file = self.temp_folder + "output.pdf"

        # Save buffer to file
        input_file = self.temp_folder + "buffer.tex"
        self.save_buffer(input_file)
        
        # Break output_file into folder path and file name
        output_filename = Path(output_file).stem
        output_path = Path(output_file).parents[0]
        
        # Create output folder tree if needed
        if not Path(output_path).exists():
            self.cache_log_msg("Info: Creating folder for output at", output_path)
            os.makedirs(Path(output_path).as_posix())

        # Compile file using LaTeX, saving to output_file
        # Command of form: pdflatex [self.temp_folder + "buffer.tex"] -output-directory=[output_dir] -job-name=[output_file_name] -interaction=batchmode
        command: str = "pdflatex " + input_file + " -output-directory=" + output_path.as_posix() + " -job-name=" + output_filename + " -interaction=batchmode"
        self.cache_log_msg("Info: Compiling PDF using following command:\n      >>>", command)
        os.system(command)
        os.system(command) # Compiling a second time to ensure references are correct.
        self.cache_log_msg("Info:", output_filename + ".pdf", "should be located at", output_path.as_posix())
        return


if __name__ == "__main__":
    # Define data for test document
    generic_section_parameters = {
        "Section_Title": "Coursework A", 
        "Section_Label": "CwA", 
        "Student_Name": "Jane Doe"
    }

    provided_dataset_dict: KeyValueTableDict = {
        "table_properties": {
            "caption": "Properties of the provided dataset for reference.",
            "element_id": "CwA_Provided_Properties",
        },
        "key_label": "Property",
        "value_label": "Value",
        "table_data": {
            "SNR (Approx.)": "60 dB",
            "\# of Classes": 5,
            "Classification Status": "Unlabelled",
            "Sampling Rate": "25 kHz",
        }
    }

    submission_data_dict: ListTableDict = {
        "table_properties": {
            "caption": """Submitted data properties for reference. As outlined in the coursework specification, this should include an Index and Class vector.
                If you have labelled every identified pulse, you should expect the number of class entries to match the number of index entries in your submission data.""",
            "element_id": "CwA_Submitted_Properties",
        },
        "table_keys": ["Name", "Data Type", "Data Shape"],
        "table_data": [
            {
                "Name": "Index",
                "Data Type": "\\textless class `numpy.ndarray'\\textgreater",
                "Data Shape": [1, 2753],
            },
            {
                "Name": "Class",
                "Data Type": "\\textless class `numpy.ndarray'\\textgreater",
                "Data Shape": [1, 2753],
            },
        ],
    }

    submission_index_performance_table: KeyValueTableDict = {
        "table_properties": {
            "caption": "Index identification performance, reported as precision and recall. In both cases, a value closer to 1.0 is better.",
            "element_id": "CwA_Index_Perf",
        },
        "key_label": "Metric",
        "value_label": "Value",
        "table_data": {
            "Precision": "0.7854",
            "Recall": "0.8862",
        }
    }

    confusion_matrix_dict: ConfusionMatrixDict = {
        "figure_properties": {
            "caption": """Confusion matrix for the dataset 2 submission file. A good result should have most values sitting along the lead diagonal. 
                The raw count has been used here instead of percentage to provide you with additional insight.""",
            "element_id": "CwA_Confusion_Matrix"
        },
        "confusion_matrix": [[456,14,1,6,4],[50,419,1,1,14],[3,8,418,5,3],[10,10,209,232,10],[29,157,0,7,276]],
    }

    error_message_test: ErrorMessageDict = {
        "message": """The file was either missing or did not contain the vectors as described in the coursework specification. 
            Please check both table \\ref{tb:CwA_Submitted_Properties} and your submitted file for more insight into the issue. 
            Each `.mat' submission file should contain both an `Index' and a `Class' vector. These vector names are cases sensitive!"""
    }

    # Instantiate a simple test document
    testBridge = TeXBridge("./example-templates/")

    # Assemble document
    testBridge.add_template("header.tex")
    
    testBridge.add_template("titlePage.tex", generic_section_parameters)
    
    testBridge.add_template("datasetGeneral.tex", generic_section_parameters)
    testBridge.document_buffer = testBridge.parse_complex("Provided_Dataset_Info_Table", Complex_Key_Value_Table, provided_dataset_dict)
    testBridge.document_buffer = testBridge.parse_complex("Submission_Data_Properties_Table", Complex_List_Table, submission_data_dict)
    
    testBridge.add_template("datasetSubmission.tex", generic_section_parameters)
    testBridge.document_buffer = testBridge.parse_complex("Submission_Index_Performance_Table", Complex_Key_Value_Table, submission_index_performance_table)
    testBridge.document_buffer = testBridge.parse_complex("Confusion_Matrix", Complex_Confusion_Matrix, confusion_matrix_dict)
    testBridge.document_buffer = testBridge.parse_complex("Confusion_Matrix_Bad", Complex_Error_Message, error_message_test)
    
    testBridge.add_template("footer.tex")

    # Compile final PDF
    testBridge.compile()

    # Save log file for debugging
    testBridge.save_log_cache()
