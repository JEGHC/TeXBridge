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
#       - Write TeXBridge.parse_complex()
#       - Write TeXBridge.compile()
#       - Add DocStrings and DocTest to all functions
################################################################################################################################

from pathlib import Path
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

# === Complex Element Functions ===============================================================================================

# === Main TeXBridge Class ====================================================================================================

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
    testBridge = TeXBridge()
    testBridge.add_template("header.tex")
    testBridge.add_template("titlePage.tex")
    testBridge.add_template("datasetGeneral.tex",{"Section_Title": "Hello World"})
    testBridge.add_template("datasetSubmission.tex")
    testBridge.add_template("footer.tex")
    # Compile final PDF
    testBridge.compile()

