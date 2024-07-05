################################################################################################################################
#   Filename:       TeXBridge.py
#   Summary:        A class for managing LaTeX document creation and compilation.
#   Description:    This module provides the TeXBridge class, which handles the management of LaTeX templates, document 
#                   generation, and PDF compilation. It supports debug logging and error handling for file paths and LaTeX 
#                   compilation.
#
#   Contributors:   Dr J. G-H-Cater
#   Version:        1.1.2023-11-05
#
#   Dependencies:   pathlib, typing, re, os
#
#   ToDo:
#       - Add DocTest to all functions
################################################################################################################################

from pathlib import Path
from typing import Any, Callable, TypedDict
import re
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
        """
        Initialize the exception with a message, path, and any additional arguments.
        
        Args:
            TeXBridge (TeXBridge): The TeXBridge instance that raised the exception.
            path (str): The invalid or unsuitable file path.
            message (str, optional): The error message to be displayed. Defaults to a generic message.
            *args (object): Additional arguments to pass to the base Exception class.
        """
        self.message = message + "\n\tPath: " + path
        TeXBridge._cache_log_msg(self.message)
        TeXBridge._save_log_cache()
        super().__init__(self.message, *args)

# === Main TeXBridge Class =====================================================================================================

class TeXBridge:
    """
    A class for managing LaTeX document creation, handling templates, and compiling documents into PDFs.

    This class provides methods to manage LaTeX templates, generate LaTeX documents by replacing placeholders,
    and compile the resulting documents into PDFs. It supports debug logging and error handling for file paths
    and LaTeX compilation issues.

    Attributes:
        template_folder (str): The directory where LaTeX template files are located.
        _temp_folder (str): The directory for storing temporary files during document creation and compilation.
        document_buffer (str): A buffer that holds the LaTeX document content during generation.
        debug_mode (bool): If True, enables debug logging of operations and errors.
        _log_cache (str): A cache of log messages for debugging and error reporting.
    """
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
        """
        Initialize the TeXBridge instance with specified folders and options.
        
        Args:
            template_folder (str, optional): The folder where template files are located. Defaults to './templates/'.
            temp_folder (str, optional): The folder where temporary files will be stored. Defaults to './temp/TeXBridge/'.
            debug_mode (bool, optional): Whether to enable debug mode. Defaults to True.
            preload_document_buffer (str, optional): Initial content for the document buffer. Defaults to an empty string.
        
        Raises:
            TeXBridgePathError: If the template folder does not exist.
        """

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
        
        # Create Temp folder (if missing).
        Path(temp_folder).mkdir(parents=True, exist_ok=True)
        self._temp_folder = temp_folder
    

    def _cache_log_msg(self, *msg) -> None:
        """
        Add messages to the log cache and print them if debug mode is enabled.
        
        Args:
            *msg (object): Messages or objects to be converted to strings and added to the log cache.
        """
        message: str = ""

        # Generate message from msg arguments. Add spaces and newline, convert elements to str.
        message = " ".join(str(part) for part in msg)

        # Add message to log_cache
        self._log_cache += message + "\n"

        # If debug_mode, echo message to terminal
        if self.debug_mode:
            print(message)



    def _save_log_cache(self, filename: str | None = None) -> None:
        """
        Save the log cache to a specified file or to the default location.
        
        Args:
            filename (str | None, optional): The file path where the log cache will be saved. Defaults to 'temp_folder/run.log'.
        """
        if filename is None:
            filename = self._temp_folder + "run.log"

        print("Info: Saving log file at", filename)

        # Write buffer to file
        Path(filename).write_text(self._log_cache)
        

    def add_template(self, template_name: str, replacement_dict: dict[str, Any] = {}, auto_parse: bool = True) -> None:
        """ Adds the contents of a template '.tex' file into the document buffer. Will apply a replacement parse using the replacement dictionary if auto_parse is set to true.

        Args:
            template_name (str): The name of the template file (located in the template folder)
            replacement_dict (dict[str, Any], optional): A dictionary formed of placeholder IDs as keys (without angular brackets) and replacement text as values. Defaults to {}.
            auto_parse (bool, optional): Whether to apply the replacement dictionary after loading the template file into the document buffer. Defaults to True.

        Raises:
            TeXBridgePathError: An error raised if the template file is not found for any reason.
        """
        template_path = Path(self.template_folder) / template_name
        if not template_path.exists():
            self._cache_log_msg("Warn: Unable to continue, saving current document buffer to",  self._temp_folder + "snapshot.tex")
            self.save_buffer(self._temp_folder + "snapshot.tex")

            raise TeXBridgePathError(
                self,
                str(template_path), 
                "Error: Specified template does not appear to exist in the template folder. Please check that you are pointing to the correct file:"
            )

        temp_buffer = template_path.read_text()

        if auto_parse:
            self.document_buffer += self.parse_replacement(replacement_dict, temp_buffer)
        else:
            self.document_buffer += temp_buffer


    def has_placeholders(self, include_generators: bool = True, include_replacement: bool = True) -> bool:
        """ Check if the document buffer contains placeholders or generators.

        This method searches the `document_buffer` for specific patterns to determine if there are any placeholders 
        or generator markers that need to be addressed. Placeholders are identified by the `<PLACEHOLDER>` syntax,
        and generator markers are identified by the `<<GENERATOR>>` syntax.

        Args:
            include_generators (bool, optional): If True, the method will check for generator markers in the `document_buffer`. Defaults to True.
            include_replacement (bool, optional): If True, the method will check for placeholder markers in the `document_buffer`. Defaults to True.

        Returns:
            bool: Returns `True` if any placeholders or generator markers are found based on the specified flags; otherwise, returns `False`.
        """
        replacement_exp = re.compile(r"(?<!<)<[\w\s]*>(?!>)")
        generator_exp = re.compile(r"<<[\w\s]*>>")

        replacement_found = include_replacement and (replacement_exp.search(self.document_buffer) is not None)
        generator_found = include_generators and (generator_exp.search(self.document_buffer) is not None)

        return replacement_found or generator_found


    def get_replacement_placeholders(self) -> set:
        """
            Retrieve all replacement placeholders from the document buffer.

            This method searches the `document_buffer` for replacement placeholders using the `<PLACEHOLDER>` 
            syntax. It returns a set of all unique placeholders found. The regex pattern used ensures that 
            placeholders are identified by the `<PLACEHOLDER>` format, avoiding overlap with any potential 
            generator markers.

            Returns:
                set: A set (or empty set) of unique replacement placeholders found in the `document_buffer`.

            Examples:
                >>> bridge = TeXBridge()
                >>> bridge.document_buffer = "This is a <placeholder1>, <placeholder2> and <<generator1>> example."
                >>> bridge.get_replacement_placeholders()
                {'placeholder1', 'placeholder2'}
        """
        replacement_exp = re.compile(r"(?<=[^<]<)[\w\s]*(?=>[^>])")
        return set(replacement_exp.findall(self.document_buffer))
    
    def get_generator_placeholders(self) -> set:
        """
            Retrieve all generator placeholders from the document buffer.

            This method searches the `document_buffer` for generator placeholders using the `<<GENERATOR>>` 
            syntax. It returns a set of all unique generator placeholders found. The regex pattern used 
            ensures that generator placeholders are identified by the `<<GENERATOR>>` format.

            Returns:
                set: A set of unique generator placeholders found in the `document_buffer`.

            Examples:
                >>> bridge = TeXBridge()
                >>> bridge.document_buffer = "This is a <placeholder1>, <<generator1>> and <<generator2>> example."
                >>> bridge.get_generator_placeholders()
                {'generator1', 'generator2'}
        """
        generator_exp = re.compile(r"(?<=<<)[\w\s]*(?=>>)")
        return set(generator_exp.findall(self.document_buffer))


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
        placeholders = set(re.findall(r"(?<!<)<[\w\s]*>(?!>)", buffer))

        # Step through each placeholder and replace using the replacement dictionary where available
        for placeholder in placeholders:
            key = placeholder.strip("<>")
            if key in replacement_dictionary:
                buffer = buffer.replace(placeholder, str(replacement_dictionary[key]))
            else:
                # Record if placeholder is not found in dictionary
                self._cache_log_msg("Warn: Placeholder", key, "not found in provided replacement dictionary.")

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
        buffer = buffer.replace(f"<<{placeholder}>>", content)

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
        Path(tex_file_name).write_text(self.document_buffer)
    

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
        
        # Create output folder tree (if needed)
        output_path.mkdir(parents=True, exist_ok=True)

        # Compile file using LaTeX, saving to output_file
        # Command of form: pdflatex [self.temp_folder + "buffer.tex"] -output-directory=[output_dir] -job-name=[output_file_name] -interaction=batchmode
        command: str = f"pdflatex {input_file} -output-directory={output_path.as_posix()} -job-name={output_filename} -interaction=batchmode"
        self._cache_log_msg("Info: Compiling PDF using following command:\n      >>>", command)
        os.system(command)
        os.system(command) # Compiling a second time to ensure references are correct.
        self._cache_log_msg("Info:", f"{output_filename}.pdf should be located at {output_path.as_posix()}")


if __name__ == "__main__":
    pass