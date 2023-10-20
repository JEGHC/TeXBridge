# Summary

TeX-Bridge is a Python-LaTeX templateing workflow designed to support rapid production of data-driven LaTeX documents from Python.
It uses a mix a LaTeX template snippets, and python generator functions to create full compilable LaTeX documents.
Simple keyword placeholder replacements are possible using Python dictionaries as each template is loaded, while more complex elements use special complex generator functions.

# Installation

We recommend that you add TeX-Bridge to existing projects using the [Git Submodules feature](https://git-scm.com/book/en/v2/Git-Tools-Submodules).

## Requirements

[TODO]

# Recommended Workflow

The following section outlines the recommended workflow when using Tex-Pipe to create documents.

## Template Creation

1. Design a target template TeX file using a standard LaTeX editor. This may be placed in `templates/target/`. Ensure that all elements appear how you would like them to, using demo data and values.

3. Identify any complex elements that you may wish the TeX-Pipe class to generate. See the [full list of complex elements](#Complex-Elements) for reference. Remove these elements, replacing them with unique `<<Complex_Element_ID>>` placeholders. We recommend making note of each complex element placeholder ID and it's purpose in a comment block at the top of the template file.

4. Go through the template file, identifying any text entries that need to be parameterized, and replacing them with a `<Suitable_Parameter_Name>`. This name should not include any spaces, and will be the key used in the replacement dictionary by the TeX-Pipe class. As before, we recommend adding a comment block to the top of the template to document each parameter used and it's intended use within the document.

2. Break the target template file into logical pieces, placing these into the `templates/` folder. Think carefully about which sections you may want to repeat within the document multiple times, or which elements may move around in the final layout - this will help you identify good piece separation. Each template piece can be imported into the final document as many times as required. At the very least, we recommend a `templates/header.tex` file that contains all LaTeX header information, up-to and including the `/begin{document}` line. We also recommend that you have a `templates/footer.tex` which includes any closing commands that you want to ensure are at the end of your document, along with the `/end{document}` line.

# Complex Elements

No complex elements are currently supported. 

# Contributing

If there is some feature that you feel is missing and wish to contribute to this project, then you are most welcome to do so, however we ask that you follow a process to help us ensure that the live master branch is always ready for use. 

## Reporting Issues

[UPDATE TO OUTLINE ISSUE REPORTING PROCESS]

## Contributing Code

We use a feature branch approach for all new features. This process is as follows:
1. Create a local feature branch (with suitable name), and add your feature code accordingly.
2. Update the documentation to fully document the feature. For example, if you create a new Complex Element, be sure to add it to the documentation above in this readme.
3. Publish the branch to this git repository.
4. Create a pull request and assign it to the maintainer of this project - (currently jeghc20) providing any further information in the pull request as necessary. Be sure to link any associated issues, labels, or milestones.