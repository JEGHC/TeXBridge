**Table of Contents:**

- [Summary](#summary)
- [The TeXBridge Workflow](#the-texbridge-workflow)
    - [Example Project](#example-project)
- [Templates](#templates)
    - [Placeholders](#placeholders)
    - [Repetition of Snippets](#repetition-of-snippets)
    - [Header and Footer TeX Templates](#header-and-footer-tex-templates)
- [Using the TeXBridge Class](#using-the-texbridge-class)
    - [The TeXBridge Class](#the-texbridge-class)
    - [TeXBridge Properties](#texbridge-properties)
    - [TeXBridge Methods](#texbridge-methods)
- [Installation](#installation)
    - [Requirements](#requirements)

# Summary

TeXBridge is a Python-LaTeX templateing library and workflow designed to support rapid production of data-driven LaTeX documents from Python.
It uses a mix of LaTeX template snippets and python-based LaTeX-generator functions to create a document buffer that may be exported as either raw LaTeX files or compiled PDF documents. 

> **TeX Engine for Compiling:**
> For compiled PDF documents, this library currently uses `pdflatex` - native support for alternative TeX engines may be added at a later date. If you wish to use this library with an alternative TeX command, you can export the document buffer to a .TeX file and then call your chosen TeX engine from your Python script.

Data and additional LaTeX elements may be added to the document using one of two different placeholder replacement schemes:

- In **simple replacement**, the placeholder keys are replaced using a dictionary key lookup. 
The code will simply attempt to replace any placeholders found within the LaTeX document with the contents of the replacement dictionary, using the placeholder text as the dictionary key.

- In **generator replacement**, a custom python function may be used alongside a data dictionary to generate more complex LaTeX elements. 
While you can [create your own generator function](#making-custom-generators), TeXBridge includes a handful of useful generator functions to get you started. 

The simple replacement parse may be performed manually or automatically as each template is loaded, while generator replacement must always be called manually after a template has been imported into the document buffer.

The general elements that form a TeXBridge project pipeline are shown below, as follows:

![High level workflow, showing how python data and LaTeX Template Snippets are brought together in the TeXBridge class to generate a PDF output.](./docs/HighLevelWorkflow.png)

# The TeXBridge Workflow

This project is intended to accelerate the production of PDF files from Python. It was originally designed to support rapid online feedback from automated marking solutions for university assignments. In an effort to maintain a simple yet rapid design process, it uses a mix of custom python generators, and simple text keyword replacement to add context and data to pre-made LaTeX templates.

The standard workflow is therefore made of several key steps: 
1. Build the LaTeX template files for your use case (wholesale or as snippets), placing placeholders for any elements that you wish the python script to replace.
1. Instantiate the `TeXBridge` class in your code, configuring the latex template folder location for your project (the class assumes that all templates needed will be provided here).
1. Use a `TeXBridge` object to construct your document buffer from the templates, using a mix of simple (word replacement) and complex (LaTeX Generation) parsing to replace the placeholders as needed.
1. Export the buffer as either a `.TeX` file or compiled `.PDF` file using `TeXBridge.save_buffer(...)` or `TeXBridge.compile(...)` respectively.

> **Note - Custom Generators:**
> You may choose to [build custom generator functions](#making-custom-generators) if the [built-in generators](#generators) are insufficient. These functions can then be passed to the generator parser for consumption.

## Example Project

An example set of template files and python script may be found in `./docs/example_templates/*` and `./docs/example.py`. Running this file will result in an output generated at `./temp/TeXBridge/*`. This will include both an example `.tex` file and the resulting `.pdf`. This example uses a lot of static data, but will hopefully show the key function of the TeXBridge class.

# Templates

Templates are the main backbone for the TeXBridge workflow. Each template is either a complete `.tex` file, or a smaller snippet of LaTeX saved in a `.tex` file. These templates may contain any valid LaTeX markdown, and will need to contain placeholders wherever you would like TeXBridge to generate or replace content.

Examples of such templates may be found in [./docs/example_templates](./docs/example_templates/) for reference.

## Placeholders

For simple replacement, the placeholder must be of the form `<PlaceholderID>`, where `PlaceholderID` is the key used in the replacement dictionary when parsing the document with the replacement parser. This is best used when values or text will need replacement with simple static entires - for example when inserting a name or mark into the document.

In contrast, generator replacement allows TeXBridge to utilise [generation functions](#built-in-generators) to produce more complex LaTeX elements, such as plots and tables. These replacement locations are denoted using generator placeholders of the form `<<PlaceholderID>>`. 

## Repetition of Snippets

The `PlaceholderID` is used by TeXBridge to identify which parts of the document to replace at any given moment. 
This `PlaceholderID` may be repeated multiple times in the same document, however all identical `PlaceholderID`'s will be replaced with the replacement content when parsed. 
The order that templates are imported and parsed is therefore critical if you intend to have multiple different sections generated from the same template snippet. 

For example, if we had a template named `chapter.tex` that uses a replacement placeholder, `<SectionTitle>`, to change the title of the section and a generator placeholder, `<<MyTable>>`, to add a table, we could use this snippet twice to create two different sections as follows:

```python
from TeXBridge.TeXBridge import *
from TeXBridge.generators import tables

# Define the data we will use in our two table example
# Note, the generator parser will enforce use of TypedDict types for type safety
TestAResults: tables.KeyValueTableProperties = {
    "caption": "Results from experiment A.",
    "data":  {"Reading": "Flowing", "Temperature": 7000},
    "label": "ResultATable"
}

TestBResults: tables.KeyValueTableProperties = {
    "caption": "Results from experiment B.",
    "data":  {"Reading": "Frozen", "Result B": -230},
    "label": "ResultBTable"
}

# Create a new TeXBridge document with default settings
document = TeXBridge()

# Import the header for the document
document.add_template("header.tex")

# Import first section, and perform replacement with associated data.
document.add_template("chapter.tex", {"SectionTitle":"Result A"})
document.parse_generator("MyTable", tables.key_value_table, TestAResults)

# Import second section and perform replacement on the second set of placeholders now added.
document.add_template("chapter.tex", {"SectionTitle":"Result B"})
document.parse_generator("MyTable", tables.key_value_table, TestBResults)

# Import the closing elements for the document
document.add_template("footer.tex")

# Output the final document as a pdf named Output.pdf
document.compile("./Output.pdf")
```

By parsing the template content as it is added to the document buffer, we have avoided having duplicated `<PlaceholderID>`'s that need different content. This code will use the default `./templates/` directory and assumes that `header.tex`, `footer.tex` and `chapter.tex` will be provided.

## Header and Footer TeX Templates

If you are constructing your document from multiple snippet files, then you will need to ensure that the constructed LaTeX document has all the header and import elements before starting. For this, a pair of header and footer templates are recommended.

The header template should usually include all elements up-to and including the `\begin{document}` command. The footer often only requires an `\end{document}` command. Examples of these files may be found in the `./docs/example_templates/` example files.

# Using the TeXBridge Class

Once you have constructed your templates and any additional generator functions, you may then use the TeXBridge class to construct your document. This process will be somewhat specific to your use case, however below is an example flowchart that may be used for standard document creation.

![Python workflow for TeXBridge, showing how the add_template(), parse_generator() and compile() functions may be used with other external files and data to construct a PDF file.](./docs/IntendedClassUsage.png)

## The TeXBridge Class

The TeXBridge class has a number of arguments that may defined during instantiation. The general form for this class is:

```python
TeXBridge(
    template_folder: str = "./templates/", 
    temp_folder: str = "./temp/TeXBridge/", 
    debug_mode: bool = True, 
    preload_document_buffer: str = ""
) -> None
```

| Argument                | Function                                                                                     |
|-------------------------|----------------------------------------------------------------------------------------------|
| template_folder         | The folder location where all templates are located.                                         |
| temp_folder             | A temporary working folder, used during the document generation.                             |
| debug_mode              | Causes the class to print additional debug messages to the terminal when true.               |
| preload_document_buffer | A string that may be loaded directly into the document buffer on instantiation of the class. |

## TeXBridge Properties

The TeXBridge class has a number of internal properties. These take the form:

```python
template_folder: str    # The folder where all tex templates are located.
_temp_folder: str       # The folder where all temporary files will be placed during operation.
document_buffer: str    # A buffer that contains the document contents during generation.
debug_mode: bool        # Whether debug mode is enabled.
_log_cache: str = ""    # A buffer for all debug messages, used to generate crash logs.
```

## TeXBridge Methods

TeXBridge has a range of methods, largely used to form the document buffer and output generated files.

### Template Methods

The template methods allow for manipulation and application of template LaTeX files.

```python
TeXBridge.add_template(
    template_name: str, 
    replacement_dict: dict[str, Any] = {}, 
    auto_parse: bool = True
) -> None
```

| Argument         | Function                                                                                    |
|------------------|---------------------------------------------------------------------------------------------|
| template_name    | The name of the template file to be added to the document buffer.                           |
| replacement_dict | A dictionary of replacement values, with the placeholders as keys and contents as values.   |
| auto_parse       | Whether the replacement dictionary should be applied at the point of import (default true). |

<!-- 
Possible Future Methods:
- TeXBridge.set_template_folder()
- TeXBridge.get_template_folder()
- TeXBridge.get_templates() <- Returns a list of available template files in the current template folder
-->

### Parsers

Parser methods are used to process the document buffer and replace placeholders with the desired content.
There are two key versions of parser. 

The replacement parser simply replaces all matching placeholders with the provided strings.
Replacement placeholders are denoted with singular angular brackets (e.g. `<Example_Placeholder>`). 
The replacement parser can replace multiple different placeholders in one pass.

```python
TeXBridge.parse_replacement(
    replacement_dictionary: dict, 
    buffer: str | None = None
) -> str
```

| Argument               | Function                                                                                  |
|------------------------|-------------------------------------------------------------------------------------------|
| replacement_dictionary | A dictionary of replacement values, with the placeholders as keys and contents as values. |
| buffer                 | The document buffer to work with. The function will operate directly on the internal document buffer if no buffer is provided, otherwise it only returns the new buffer as a string, leaving the internal buffer alone. |

The generator parser takes a placeholder, generator function and properties, and uses the generator to generate LaTeX content that will replace the placeholder in the document.
Generator placeholders are denoted with double angular brackets (e.g. `<<Example_Placeholder>>`).

```python
TeXBridge.parse_generator(
    placeholder: str, 
    generator_function: Callable, 
    generator_properties_dictionary: TypedDict, 
    buffer: str | None = None
) -> str
```

| Argument                        | Function                                                                                           |
|---------------------------------|----------------------------------------------------------------------------------------------------|
| placeholder                     | The placeholder keyword to replace (not including '<<' or '>>' markers).                           |
| generator_function              | The function to use when generating the content to replace the placeholder in the document buffer. |
| generator_properties_dictionary | The dictionary, passed to the generator function to set the properties for the generator.          |
| buffer                          | The document buffer to work with. The function will operate directly on the internal document buffer if no buffer is provided, otherwise it only returns the new buffer as a string, leaving the internal buffer alone. |

### Document Buffer Management

Document buffer methods allow manipulation of the document buffer, and are used to output the document buffer as either a complied pdf file or a raw LaTeX file.

```python
TeXBridge.save_buffer(tex_file_name: str | None = None) -> None
```

```python
TeXBridge.compile(output_file: str | None = None) -> None
```
### Utility Methods

Utility methods are intended for internal use within the class to aid operation and debugging.

```python
TeXBridge._cache_log_msg(*message) -> None
```

```python
TeXBridge._save_log_cache(filename: str | None = None) -> None
```

# Installation

TeXBridge is currently configured as a Git submodule for easy addition into other projects. This section describes the alternative approach therefore required to include it in your existing Git projects.

## Adding to an existing project

We recommend that you add TeXBridge to existing projects using the [Git Submodules feature](https://git-scm.com/book/en/v2/Git-Tools-Submodules). To do this, start a Git terminal in the project you wish to install TeXBridge into, and run the following command:

```bash
git submodule add https://github.bath.ac.uk/jeghc20/TeXBridge
git commit -am 'Add TeXBridge module'
git push origin master
```

Anyone who pulls this change into their local repository will have to use the `--recurse-submodules` command, as follows:

```bash
git pull --recurse-submodules
```

### Cloning a project that uses the TeXBridge Submodule

When cloning a project that includes the TeXBridge submodule into a new local repository, you must remember to also **initialise the submodule**. This is done using the following commands:

```bash
git submodule init
git submodule update
```

Alternatively, you could clone the project using the `--recurse-submodules` argument, for example:

```bash
git clone --recurse-submodules https://github.com/exampleUser/exampleProject
```

### Updating TeXBridge Module in a Project

If you wish to update to a later release of TeXBridge within a project, simply use the following command within the project directory:

```bash
git submodule update --remote TeXBridge
```

## Importing the TeXBridge Class and Generators

Once TeXBridge is installed, you will need to import the elements you wish to use. Here are several examples:

```python
# Import everything
import TeXBridge.TeXBridge as TeXBridge
from TeXBridge import generators

# Import a specific generator group
from TeXBridge.generators import tables
```

## Requirements

The default TeXBridge class has no python dependencies, however some of the generator functions require specific LaTeX libraries. These are described in the [Build-In Generators](#built-in-generators) section.

# LaTeX Generator Functions

LaTeX Generators are used by the TeXBridge python class to generate valid LaTeX syntax of complex elements, such as plots and tables. While these elements could be created as a raw string and then inserted into the document using simple replacement parsing, the generators help handle the heavy lifting, accelerating the development of document automation. Each generator is expected to take a single dictionary as an argument, and returns a string of valid multi-line LaTeX syntax.

## Built-In Generators

The TeXBridge module includes a number of useful common generators built in, the code for which may be found in the `./generators/` folder.

### Plots

The plots module provides functions to generate LaTeX plots of data.

> **LaTeX dependency - PGFPlots**
> This module requires the **pgfplots** library for correct compilation. 
> 
> The configuration used during internal testing also imports **colorbrewer** for better plot coloring:
> ```latex
> \usepackage{pgfplots}
> \pgfplotsset{compat=1.18}
> \usepgfplotslibrary{colorbrewer}
> \pgfplotsset{
> 	colormap/PuBu-9
> }
> ```

#### Confusion Matrix

The `confusion_matrix(...)` function generates a confusion matrix using a list of lists as data.
This function uses a parameter dictionary of type `ConfusionMatrixProperties`, structured as follows:

| Parameter        | Description                                                                                                               | Data Type  | Required? |
|------------------|---------------------------------------------------------------------------------------------------------------------------|------------|-----------|
| caption          | The caption to show under the plot.                                                                                       | str        | Yes       |
| label            | The label/reference ID used in LaTeX to point to the plot.                                                                | str        | Yes       |
| data             | The data for the confusion matrix. Presented as a list of lists, with the inner most list forming the rows of the matrix. | list[list] | Yes       |
| axis_tick_labels | Headings used for both the x- and y-axis ticks (since confusion matrices should match).                                   | list       | No        |
| x_axis_label     | Label for the x-axis of the plot (defaults to 'Predicted Class').                                                         | str        | No        |
| y_axis_label     | Label for the y-axis of the plot (defaults to 'Actual Class').                                                            | str        | No        |

### Tables

The tables module provides functions to generate LaTeX tables from data.

> **LaTeX recommendation**
> The configuration used during internal testing uses **booktabs** and **caption** for better table rendering:
> ```latex
> \usepackage{booktabs} % Enhances the quality of tables
> \usepackage[font=small,labelfont=bf]{caption} % Caption font size and bold control.
> ```

#### Key-Value Table

The `key_value_table(...)` function generates a two column table using a dictionary for the data. The key forms the first column, while the values form the second.
This function uses a parameter dictionary of type `KeyValueTableProperties`, structured as follows:

| Parameter        | Description                                                                                  | Data Type  | Required? |
|------------------|----------------------------------------------------------------------------------------------|------------|-----------|
| caption          | The caption to show with the table.                                                          | str        | Yes       |
| label            | The label/reference ID used in LaTeX to point to the table.                                  | str        | Yes       |
| data             | The data to be shown in the table. Keys form the first column, while values form the second. | dict       | Yes       |
| key_heading      | Heading used for the first column of the table (defaults to 'Key').                          | str        | No        |
| value_heading    | Heading used for the second column of the table (defaults to 'value').                       | str        | No        |

#### Dictionary-List Table

The `dictionary_list_table(...)` function generates a multi-column table using a list of dictionaries. 
Each dictionary forms a row in the table and may be whitelisted to only plot specific key entries.
This function uses a parameter dictionary of type `DictionaryListTableProperties`, structured as follows:

| Parameter        | Description                                                                                  | Data Type  | Required? |
|------------------|----------------------------------------------------------------------------------------------|------------|-----------|
| caption          | The caption to show with the table.                                                          | str        | Yes       |
| label            | The label/reference ID used in LaTeX to point to the table.                                  | str        | Yes       |
| data             | The data to be shown in the table. Keys form the first column, while values form the second. | list[dict] | Yes       |
| key_heading      | Heading used for the first column of the table (defaults to 'Key').                          | str        | No        |
| value_heading    | Heading used for the second column of the table (defaults to 'value').                       | str        | No        |

### Utilities

The utilities module provides functions to help with manipulating generator placeholders.

> **LaTeX Dependency**
> This module requires the **xcolor** library for correct compilation.

#### Blank

The `blank({})` generator that returns a blank string, to enable removal of unused generator placeholders. This function must be passed a blank dictionary to meet the generator function design requirements.

#### Replace

The `replace(...)` generator that performs a simple direct replacement operation on the generator placeholder.
This function uses a parameter dictionary of type `ReplacementProperties`, structured as follows:

| Parameter        | Description                                                                                  | Data Type  | Required? |
|------------------|----------------------------------------------------------------------------------------------|------------|-----------|
| text             | The string used to replace the generator placeholder.                                        | str        | Yes       |

#### Error Message

The `error_message(...)` generator generates a simple error message format that can be rendered into the LaTeX document for viewing.
This function uses a parameter dictionary of type `ErrorProperties`, structured as follows:

| Parameter        | Description                                                                                  | Data Type  | Required? |
|------------------|----------------------------------------------------------------------------------------------|------------|-----------|
| message          | The error message you wish to include in the document. It will be prepended with 'ERROR: '.  | str        | Yes       |

## Making Custom Generators

If you require generation of a LeTeX element not currently supported, you may need to build your own custom generator function. This function must meet a small set of criteria to play nicely with TeXBridge:
- The generator should **receive a single argument** in the form of **a properties dictionary** (of type TypedDict or child of TypedDict). This properties dictionary should use a key:value pairing to help set all properties for the generated LaTeX element.
- The generator must **return a single string of valid LaTeX syntax**. This syntax may include additional placeholders for later processing if you so desire.
- The generator function should be **stand-alone** and not refer to the TeXBridge class in any way. 
- Typesetting the properties dictionary is advised for later ease of development and use.

The built-in generators found in `./generators/` may be used as reference when building your own generator functions.

# Contributing

If there is some feature that you feel is missing and wish to contribute to this project, then you are welcome to do so, however we ask that you follow a process to help us ensure that the live master branch is stable and ready for use in peoples projects. 

## Contributing Code

We use a feature branch approach for all new features. This process is as follows:
1. Create a local feature branch (with suitable name), and add your feature code accordingly.
2. Update the documentation to fully document the feature. For example, if you create a new generator function, be sure to add it to the documentation above in this readme.
3. Publish the branch to this git repository.
4. Create a pull request and assign it to the maintainer of this project - (currently jeghc20) providing any further information in the pull request as necessary. Be sure to link any associated issues, labels, or milestones.

## Reporting Issues

[TODO]: UPDATE TO OUTLINE ISSUE REPORTING PROCESS

---

# Recommended Workflow (move to template folder)

The following section outlines the recommended workflow when using Tex-Pipe to create documents.

## Template Creation

1. Design a target template TeX file using a standard LaTeX editor. This may be placed in `templates/target/`. Ensure that all elements appear how you would like them to, using demo data and values.

2. Identify any complex elements that you may wish the TeX-Pipe class to generate. See the [full list of generator elements](#latex-generator-functions) for reference. Remove these elements, replacing them with unique `<<Complex_Element_ID>>` placeholders. We recommend making note of each complex element placeholder ID and it's purpose in a comment block at the top of the template file.

3. Go through the template file, identifying any text entries that need to be parameterized, and replacing them with a `<Suitable_Parameter_Name>`. This name should not include any spaces, and will be the key used in the replacement dictionary by the TeX-Pipe class. As before, we recommend adding a comment block to the top of the template to document each parameter used and it's intended use within the document.

4. Break the target template file into logical pieces, placing these into the `templates/` folder. Think carefully about which sections you may want to repeat within the document multiple times, or which elements may move around in the final layout - this will help you identify good piece separation. Each template piece can be imported into the final document as many times as required. At the very least, we recommend a `templates/header.tex` file that contains all LaTeX header information, up-to and including the `/begin{document}` line. We also recommend that you have a `templates/footer.tex` which includes any closing commands that you want to ensure are at the end of your document, along with the `/end{document}` line.
