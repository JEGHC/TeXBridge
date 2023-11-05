################################################################################################################################
#   Filename:       TeXBridge.py
#   Summary:        
#   Description:    
#
#   Contributors:   Dr J. G-H-Cater
#   Version:        1.1.2023-11-05
#
#   Dependencies:   
#
#   ToDo:
#       - Add DocStrings and DocTest to all functions
################################################################################################################################

from pathlib import Path
from typing import Any, Callable, TypedDict
from re import findall
import os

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
        TeXBridge._cache_log_msg(self.message)
        TeXBridge._save_log_cache()
        super().__init__(self.message, *args)

# === Main TeXBridge Class =====================================================================================================

class TeXBridge:
    template_folder: str    # The folder where all tex templates are located.
    _temp_folder: str       # The folder where all temporary files will be placed during operation.
    document_buffer: str    # A buffer that contains the document contents during generation.
    debug_mode: bool        # Whether debug mode is enabled.
    _log_cache: str = ""    # A buffer for all debug messages, used to generate crash logs.
    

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
        self._cache_log_msg("Info: Instantiated TeXBridge with following settings:")
        self._cache_log_msg("      debug_mode:", self.debug_mode)
        self._cache_log_msg("      temp_folder:", temp_folder)
        self._cache_log_msg("      template_folder:", template_folder)
        self._cache_log_msg("      document_buffer:", self.document_buffer)
        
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
            self._cache_log_msg("Info: Creating temp folder at", temp_folder)
            os.makedirs(Path(temp_folder).as_posix())
        self._temp_folder = temp_folder
        return
    

    def _cache_log_msg(self, *msg) -> None:
        # Initialise empty log message
        message: str = ""

        # Generate message from msg arguments. Add spaces and newline, convert elements to str.
        for i, msg_part in enumerate(msg):
            if i > 0:
                message += " "
            message += str(msg_part)

        # Add message to log_cache
        self._log_cache += message + "\n"

        # If debug_mode, echo message to terminal
        if self.debug_mode:
            print(message)

        return


    def _save_log_cache(self, filename: str | None = None) -> None:
        # Default saving to temp_folder/run.log
        if filename is None:
            filename = self._temp_folder + "run.log"

        print("Info: Saving log file at", filename)

        # Write buffer to file
        with open(filename, "w") as log_file:
            log_file.write(self._log_cache)
        return
        

    def add_template(self, template_name: str, replacement_dict: dict[str, Any] = {}, auto_parse: bool = True) -> None:
        """ Adds the contents of a template '.tex' file into the document buffer. Will apply a replacement parse using the replacement dictionary if auto_parse is set to true.

        Args:
            template_name (str): The name of the template file (located in the template folder)
            replacement_dict (dict[str, Any], optional): A dictionary formed of placeholder IDs as keys (without angular brackets) and replacement text as values. Defaults to {}.
            auto_parse (bool, optional): Whether to apply the replacement dictionary after loading the template file into the document buffer. Defaults to True.

        Raises:
            TeXBridgePathError: An error raised if the template file is not found for any reason.
        """
        # Check if template of given name exists in template_folder.
        if not Path(self.template_folder + template_name).exists():
            # If not... save document buffer to file 
            self._cache_log_msg("Warn: Unable to continue, saving current document buffer to",  self._temp_folder+"snapshot.tex")
            self.save_buffer(self._temp_folder+"snapshot.tex")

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
            self.document_buffer += self.parse_replacement(replacement_dict, temp_buffer)
        else:
            self.document_buffer += temp_buffer
        return


    def parse_replacement(self, replacement_dictionary: dict, buffer: str | None = None) -> str:
        """ Takes a dictionary of placeholders as keys and replacement text as values and replaces all matched placeholders in the document buffer.

        This function will operate directly upon the internal document_buffer, unless an alternative buffer is passed. 
        In such cases, it will instead return the parsed buffer as a string, leaving the internal document buffer alone.

        Args:
            replacement_dictionary (dict): A dictionary formed of placeholder IDs as keys (without angular brackets) and replacement text as values.
            buffer (str | None, optional): An optional buffer that, if passed, will be operated on instead of the inbuilt self.document_buffer. Defaults to operating on the classes internal document_buffer.

        Returns:
            str: The document buffer with the placeholders replaced with the content of the replacement dictionary wherever placeholder IDs match a key in the replacement dictionary.
        """
        # Defaults to work on self.document_buffer unless told otherwise
        if buffer is None:
            buffer = self.document_buffer
            store_result = True
        else:
            store_result = False

        # Search buffer for placeholders denoted with "<XXX>" syntax.
        # Converts to sets to remove duplicate entries
        # Regex: Searches for <XXX> pattern, while excluding <<XXX>> patterns
        placeholders = set(findall(r"(?<!<)<[\w\s]*>(?!>)", buffer))

        # Step through each placeholder and replace using the replacement dictionary where available
        for placeholder in placeholders:
            if placeholder.strip("<>") in replacement_dictionary:
                buffer = buffer.replace(placeholder, str(replacement_dictionary[placeholder.strip("<>")]))
            else:
                # Record if placeholder is not found in dictionary
                self._cache_log_msg("Warn: Placeholder", placeholder.strip("<>"), "not found in provided replacement dictionary.")

        # If working on the internal document buffer, then store result
        if store_result:
            self.document_buffer = buffer

        # Return buffer with placeholders replaced
        return buffer


    def parse_generator(self, placeholder: str, generator_function: Callable, generator_properties_dictionary: TypedDict, buffer: str | None = None) -> str:
        """ Takes a placeholder, generator function, and generator properties, and uses the function to generate LaTeX content that will replace the placeholder in the document buffer.

        This function will operate directly upon the internal document_buffer, unless an alternative buffer is passed. 
        In such cases, it will instead return the parsed buffer as a string, leaving the internal document buffer alone.

        Args:
            placeholder (str): The placeholder to replace (without angular brackets).
            generator_function (Callable): The generator function to use when forming the LaTeX content for replacement.
            generator_properties_dictionary (TypedDict): The properties dictionary that is passed to the generator function to configure the generated content.
            buffer (str | None, optional): An optional buffer that, if passed, will be operated on instead of the inbuilt self.document_buffer. Defaults to operating on the classes internal document_buffer.

        Returns:
            str: The document buffer with the passed placeholder replaced with generated LaTeX content.
        """
        # Defaults to work on self.document_buffer unless told otherwise
        if buffer is None:
            buffer = self.document_buffer
            store_result = True
        else:
            store_result = False

        # Run complex constructor to generate the LaTeX to insert.
        content = generator_function(generator_properties_dictionary)

        # Replace all instances of the placeholder with the the constructed content.
        buffer = buffer.replace("<<" + placeholder + ">>", content)

        # If working on the internal document buffer, then store result
        if store_result:
            self.document_buffer = buffer

        # Return buffer with placeholder replaced
        return buffer


    def save_buffer(self, tex_file_name: str | None = None) -> None:
        """ Saves the document buffer as a raw '.tex' file.

        Args:
            tex_file_name (str | None, optional): The '.tex' filename and location to be saved to. Defaults to 'self.temp_folder/buffer.tex'.
        """
        # Default saving to temp_folder/buffer.tex
        if tex_file_name is None:
            tex_file_name = self._temp_folder + "buffer.tex"

        self._cache_log_msg("Info: Saving to", tex_file_name)

        # Write buffer to file
        with open(tex_file_name, "w") as buffer_file:
            buffer_file.write(self.document_buffer)
        return
    

    def compile(self, output_file: str | None = None) -> None:
        """ Compiles the document buffer into a rendered PDF file.

        Args:
            output_file (str | None, optional): The file location that the PDF file will be saved to. Defaults to 'self.temp_folder/output.pdf'.
        """
        # Default saving to temp_folder/output.pdf
        if output_file is None:
            output_file = self._temp_folder + "output.pdf"

        # Save buffer to file
        input_file = self._temp_folder + "buffer.tex"
        self.save_buffer(input_file)
        
        # Break output_file into folder path and file name
        output_filename = Path(output_file).stem
        output_path = Path(output_file).parents[0]
        
        # Create output folder tree if needed
        if not Path(output_path).exists():
            self._cache_log_msg("Info: Creating folder for output at", output_path)
            os.makedirs(Path(output_path).as_posix())

        # Compile file using LaTeX, saving to output_file
        # Command of form: pdflatex [self.temp_folder + "buffer.tex"] -output-directory=[output_dir] -job-name=[output_file_name] -interaction=batchmode
        command: str = "pdflatex " + input_file + " -output-directory=" + output_path.as_posix() + " -job-name=" + output_filename + " -interaction=batchmode"
        self._cache_log_msg("Info: Compiling PDF using following command:\n      >>>", command)
        os.system(command)
        os.system(command) # Compiling a second time to ensure references are correct.
        self._cache_log_msg("Info:", output_filename + ".pdf", "should be located at", output_path.as_posix())
        return


if __name__ == "__main__":
    pass