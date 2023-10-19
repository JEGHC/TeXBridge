################################################################################################################################
#   Filename:       TeX_Bridge.py
#   Summary:        
#   Description:    
#
#   Contributors:   Jonathan G-H-Cater
#   Version:        1.0.19102023
#
#   Dependencies:   
################################################################################################################################

from pathlib import Path
import os, re

# === Functional Toolkit =======================================================================================================

class TeXBridgePathError(Exception):
    """Raise error for cases where file paths given were unsuitable for some reason."""
    def __init__(self, path: str, message: str = "Path used is invalid/not allowed in this situation.", *args: object) -> None:
        self.message = message + "\n Path: " + path
        super().__init__(self.message, *args)

# === Complex Element Functions ===============================================================================================

# === Main TeXBridge Class ====================================================================================================

class TeXBridge:
    template_folder: str
    temp_folder: str
    document_buffer: str
    debug_mode: bool
    
    def __init__(self, template_folder: str = "./templates/", temp_folder: str = "./temp/TeXBridge/", debug_mode: bool = True, preload_document_buffer: str = "") -> None:
        # Report error if Template folder is missing
        if not Path(template_folder).exists():
            raise TeXBridgePathError(
                template_folder, 
                "Template folder does not appear to exist. Please check that you are pointing to the correct location:"
            )
        self.template_folder = template_folder
        
        # Create Temp folder if missing.
        if not Path(temp_folder).exists():
            os.makedirs(Path(temp_folder).as_posix())
        self.temp_folder = temp_folder

        # Instantiate internal parameters
        self.debug_mode = debug_mode
        self.document_buffer = preload_document_buffer
        return
        
    def add_template(self, template_name, replacement_dict: dict = {}, auto_parse: bool = True) -> None:
        # Check if template of given name exists in template_folder.
        if not Path(self.template_folder + template_name).exists():
            # If not... save document buffer to file 
            print("Unable to continue, saving current document buffer to", self.temp_folder+"snapshot.tex")
            self.save_buffer(self.temp_folder+"snapshot.tex")

            # Raise error
            raise TeXBridgePathError(
                self.template_folder + template_name, 
                "Specified template does not appear to exist in the template folder. Please check that you are pointing to the correct file:"
            )

        # Load template of given name into temporary buffer.
        with open(self.template_folder + template_name) as template_file:
            temp_buffer: str = template_file.read()

        # Parse the temporary buffer with replacement dict. and add to document buffer
        self.document_buffer += self.parse_simple(replacement_dict, temp_buffer)
        pass

    def parse_simple(self, replacement_dict: dict, buffer: str | None = None) -> str:
        # Default to work on self.document_buffer unless told otherwise
        if buffer is None:
            buffer = self.document_buffer

        # Search buffer for placeholders denoted with "<XXX>" syntax.
        # Converts to sets to remove duplicate entries
        # Regex: Searches for <XXX> pattern, while excluding <<XXX>> patterns
        placeholders = set(re.findall(r"(?<!<)<\w*>(?!>)", buffer))

        # Step through each placeholder and replace using the replacement dictionary where available
        for placeholder in placeholders:
            if placeholder.strip("<>") in replacement_dict:
                buffer = buffer.replace(placeholder, replacement_dict[placeholder.strip("<>")])
            else:
                # Record if placeholder is not found in dictionary
                print("Warn: Placeholder", placeholder.strip("<>"), "not found in provided replacement dictionary.")

        # Return buffer with placeholders replaced
        return buffer

    def parse_complex(self, placeholder: str, complex_constructor, complex_dict: dict, buffer: str | None = None) -> str:
        pass

    def save_buffer(self, tex_file_name: str | None = None) -> None:
        # Default saving to temp_folder/buffer.tex
        if tex_file_name is None:
            tex_file_name = self.temp_folder + "buffer.tex"

        print("Info: Saving to", tex_file_name)

        # Write buffer to file
        with open(tex_file_name, "w") as buffer_file:
            buffer_file.write(self.document_buffer)
        pass

    def compile(self, output_file: str, tex_command: str, tex_path: str) -> None:
        # Save buffer to file
        # Compile file using LaTeX, saving to output_file
        pass

if __name__ == "__main__":
    testBridge = TeXBridge()
    testBridge.add_template("header.tex")
    testBridge.add_template("titlePage.tex")
    testBridge.add_template("datasetGeneral.tex",{"Section_Title": "Hello World"})
    testBridge.add_template("datasetSubmission.tex")
    testBridge.add_template("footer.tex")
    testBridge.save_buffer()
