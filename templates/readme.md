# Usage Process

1. Design a target template TeX file using a standard LaTeX editor. This may be placed in `templates/target/`. Ensure that all elements appear how you would like them to, using demo data and values.

2. Break the target file into logical pieces, placing these into the `templates/` folder. Think carefully about which sections you may want to repeat within the document multiple times, or which elements may move around in the final layout - this may help you identify good piece separation. Each template piece can be imported into the final document. At the very least, we recommend a `templates/header.tex` file that contains all LaTeX header information, up-to and including the `/begin{document}` line. We also recommend that you have a `templates/footer.tex` which includes any closing commands that you want to ensure are at the end of your document, along with the `/end{document}` line.

3. Identify any complex elements that you may wish the TeX-Pipe class to generate. See the [full list of complex elements](#Complex-Elements) for reference. Remove these elements 

4. Go through the template pieces, identifying any text entries that need to be parameterized, and replacing them with a `<Suitable_Parameter_Name>`. This name should not include any spaces, and will be the key in the replacement dictionary used within your Python script. We recommend adding a comment block to the top of each template piece to document each parameter used and it's intended use within the piece.

# Complex Elements

No complex elements are currently supported. 