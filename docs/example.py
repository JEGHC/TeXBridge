################################################################################################################################
#   Filename:       demo.py
#   Summary:        
#   Description:    
#
#   Contributors:   Dr J. G-H-Cater
#   Version:        1.1.2023-11-04
#
#   Dependencies:   
#
#   ToDo:
################################################################################################################################

# Correct the path so that this code can be run in the docs subdirectory.
import sys
 
# setting path
sys.path.append('../TeX_Bridge')

#===============================================================================================================================

from typing import Any
import generators
import TeXBridge

# Define data for test document
generic_section_parameters: dict[str, Any] = {
    "Section_Title": "Coursework Results", 
    "Section_Label": "CwA", 
    "Student_Name": "Jane Doe"
}

provided_dataset_dict: generators.tables.KeyValueTableProperties = {
    "caption": "Properties of the provided dataset for reference.",
    "label": "CwA_Provided_Properties",
    "key_heading": "Property",
    "value_heading": "Value",
    "data": {
        "SNR (Approx.)": "60 dB",
        "Number of Classes": 5,
        "Classification Status": "Unlabelled",
        "Sampling Rate": "25 kHz",
    }
}

submission_data_dict: generators.tables.DictionaryListTableProperties = {
    "caption": "Submitted data properties for reference. As outlined in the coursework specification, this should include an Index and Class vector. \
        If you have labelled every identified pulse, you should expect the number of class entries to match the number of index entries in your submission data.",
    "label": "CwA_Submitted_Properties",
    "key_whitelist": ["Name", "Data Type", "Data Shape"],
    "data": [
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

submission_index_performance_table: generators.tables.KeyValueTableProperties = {
    "caption": "Index identification performance, reported as precision and recall. In both cases, a value closer to 1.0 is better.",
    "label": "CwA_Index_Perf",
    "key_heading": "Metric",
    "value_heading": "Value",
    "data": {
        "Precision": "0.7854",
        "Recall": "0.8862",
    }
}

confusion_matrix_dict: generators.plots.ConfusionMatrixProperties = {
    "caption": """Confusion matrix for the dataset 2 submission file. A good result should have most values sitting along the lead diagonal. 
            The raw count has been used here instead of percentage to provide you with additional insight.""",
    "label": "CwA_Confusion_Matrix",
    "data": [[456,14,1,6,4],[50,419,1,1,14],[3,8,418,5,3],[10,10,209,232,10],[29,157,0,7,276],[456,14,1,6,4]],
}

error_message_test: generators.utilities.ErrorProperties = {
    "message": """The file was either missing or did not contain the vectors as described in the coursework specification. 
        Please check both table \\ref{tb:CwA_Submitted_Properties} and your submitted file for more insight into the issue. 
        Each `.mat' submission file should contain both an `Index' and a `Class' vector. These vector names are cases sensitive!"""
}

# Instantiate a simple test document
testBridge = TeXBridge.TeXBridge("./docs/example_templates/","./temp/TeXBridge/")

# Assemble document
testBridge.add_template("header.tex")

testBridge.add_template("title_page.tex", generic_section_parameters)

testBridge.add_template("dataset_general.tex", generic_section_parameters)
testBridge.document_buffer = testBridge.parse_generator("Provided_Dataset_Info_Table", generators.tables.key_value_table, provided_dataset_dict)
testBridge.document_buffer = testBridge.parse_generator("Submission_Data_Properties_Table", generators.tables.dictionary_list_table, submission_data_dict)

testBridge.add_template("dataset_submission.tex", generic_section_parameters)
testBridge.document_buffer = testBridge.parse_generator("Submission_Index_Performance_Table", generators.tables.key_value_table, submission_index_performance_table)
testBridge.document_buffer = testBridge.parse_generator("Confusion_Matrix", generators.plots.confusion_matrix, confusion_matrix_dict)
testBridge.document_buffer = testBridge.parse_generator("Confusion_Matrix_Bad", generators.utilities.error_message, error_message_test)

testBridge.add_template("footer.tex")

# Compile final PDF
testBridge.compile()

# Save log file for debugging
testBridge._save_log_cache()