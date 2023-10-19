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
import os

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
                Path(template_folder).as_posix, 
                "Template folder does not appear to exist. Please check that you are pointing to the correct location:"
            )
        
        # Create Temp folder if missing.
        if not Path(temp_folder).exists():
            os.makedirs(Path(temp_folder).as_posix())
        
        # Instantiate internal parameters
        self.debug_mode = debug_mode
        self.document_buffer = preload_document_buffer
        return
        
    def add_template(self, template_name, replacement_dict: dict, auto_parse: bool = True) -> None:
        # Check if template of given name exists in template_folder.
        # If not... save document buffer to file 
        # Load template of given name into temporary buffer.
        # Parse the temporary buffer with replacement dict.
        # Add temporary buffer to document_buffer.
        pass

    def parse_buffer_simple(self, replacement_dict: dict) -> None:
        pass

    def parse_buffer_complex(self, placeholder: str, complex_constructor, complex_dict: dict) -> None:
        pass

    def save_buffer(self, tex_file_name: str = "./temp/TeXBridge/buffer.tex") -> None:
        pass

    def get_buffer_as_string(self) -> str:
        pass

    def compile(self, output_file: str, tex_command: str, tex_path: str) -> None:
        pass

