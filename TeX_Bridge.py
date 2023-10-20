################################################################################################################################
#   Filename:       TeX_Bridge.py
#   Summary:        
#   Description:    
#
#   Contributors:   Jonathan G-H-Cater
#   Version:        1.0.20102023
#
#   Dependencies:   
#
#   ToDo:
#       - Write Confusion Matrix Generator
#       - Add DocStrings and DocTest to all functions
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

class GeneralTableProperties(TypedDict):
    caption: str
    table_id: str

# --- Key Value Table Generator ------------------------------------------------------------------------------------------------

class KeyValueTableDict(TypedDict):
    key_label: str
    value_label: str
    table_properties: GeneralTableProperties
    table_data: dict

def Complex_Key_Value_Table(key_value_table_dict: KeyValueTableDict) -> str:
    # Table header entry
    content = "\\begin{table} [h]\n" \
        "\t\\caption{" + key_value_table_dict["table_properties"]["caption"] + "}\n" \
        "\t\\label{tb:" + key_value_table_dict["table_properties"]["table_id"] + "}\n" \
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
    table_properties: GeneralTableProperties
    table_keys: list
    table_data: list[dict]

def Complex_List_Table(list_table_dict: ListTableDict) -> str:
    # Table config entry
    content = "\\begin{table} [h]\n" \
        "\t\\caption{\n\t\t" + list_table_dict["table_properties"]["caption"] + "\n\t}\n" \
        "\t\\label{tb:" + list_table_dict["table_properties"]["table_id"] + "}\n" \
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

# Confusion Matrix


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
        print("################## Starting")
        # Default to work on self.document_buffer unless told otherwise
        if buffer is None:
            buffer = self.document_buffer

        # Run complex constructor to generate the LaTeX to insert.
        content = complex_constructor(complex_dict)

        print(content)
        print("Replacing","<<" + placeholder + ">>")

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
            os.makedirs(output_path.as_posix())

        # Compile file using LaTeX, saving to output_file
        # Command of form: pdflatex [self.temp_folder + "buffer.tex"] -output-directory=[output_dir] -job-name=[output_file_name] -interaction=batchmode
        command: str = "pdflatex " + input_file + " -output-directory=" + output_path.as_posix() + " -job-name=" + output_filename + " -interaction=batchmode"
        self.cache_log_msg("Info: Compiling PDF using following command:\n      >>>", command)
        os.system(command)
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
                "table_id": "CwA_Provided_Properties",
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
            "table_id": "CwA_Submitted_Properties",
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
                "table_id": "CwA_Index_Perf",
        },
        "key_label": "Metric",
        "value_label": "Value",
        "table_data": {
            "Precision": "0.7854",
            "Recall": "0.8862",
        }
    }

    # Instantiate a simple test document
    testBridge = TeXBridge()

    # Assemble document
    testBridge.add_template("header.tex")
    
    testBridge.add_template("titlePage.tex", generic_section_parameters)
    
    testBridge.add_template("datasetGeneral.tex", generic_section_parameters)
    testBridge.document_buffer = testBridge.parse_complex("Provided_Dataset_Info_Table", Complex_Key_Value_Table, provided_dataset_dict)
    testBridge.document_buffer = testBridge.parse_complex("Submission_Data_Properties_Table", Complex_List_Table, submission_data_dict)
    
    testBridge.add_template("datasetSubmission.tex", generic_section_parameters)
    testBridge.document_buffer = testBridge.parse_complex("Submission_Index_Performance_Table", Complex_Key_Value_Table, submission_index_performance_table)
    
    testBridge.add_template("footer.tex")

    # Compile final PDF
    testBridge.compile()

    # Save log file for debugging
    testBridge.save_log_cache()
