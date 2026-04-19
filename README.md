# Project Overview

This project provides a workflow for processing, analyzing, and modeling flight observation data, including broadband brightness temperatures (BBT), emissivity, metadata extraction, field generation, model training, validation, and upscaling.
Use environment.yml for the conda environment. 

## Workflow Steps

1. **FTP to Flight Folders**
   - Download data from the FTP server and save to local flight folders.
   - Main functions:  
     - `execute_access_ftp_server` in `flow_structure_file_data.py`
     - `execute_save_observations_dictionary_to_pc` in `flow_structure_file_data.py`

2. **FTP to Broadband Brightness Temperatures and Emissivity**
   - Download and save BBT and emissivity data from the FTP server.
   - Main functions:  
     - `create_and_save_broadband_bt_dictionary_from_ftp_data` in `flow_structure_file_data.py`
     - `execute_save_observations_dictionary_to_pc` in `flow_structure_file_data.py`

3. **Flight Folders to Metadata**
   - Extract metadata from flight folders and save to metadata folders.
   - Main function:  
     - `execute_create_metadata_dictionary` in `flow_structure_file_data.py`

4. **Flight Folders to Fields**
   - Generate processed field dictionaries by assigning coordinates.
   - Main function:  
     - `execute_create_and_save_field_dictionary` in `flow_structure_file_data.py`

5. **Fields to Training Data Models**
   - Generate TRD and DTC models, figures, and save model coefficients.
   - Main function:  
     - `generate_full_field_trd_simulation` in `flow_structure_file_field_analysis.py`

6. **Training Data Models to Test Data Validation**
   - Validate TRD models on test data, generate validation figures and statistics.
   - Main function:  
     - `generate_and_save_validation` in `flow_structure_file_test_data.py`

7. **Fields to Upscaled Fields**
   - Upscale field data to a desired spatial resolution.
   - Main functions:  
     - `change_field_resolution` in `flow_structure_file_upscaling.py`
     - `save_upscaled_simulation` in `flow_structure_file_upscaling.py`

## Key Configuration Files and Variables

- `data_retrieval.general_variables.general_variables_fixed`
- `data_retrieval.general_variables.general_variables_tuneable`
- `data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables`
- `corrections.directional_corrections.dir_variables`
- `corrections.temporal_corrections.temp_corr_variables`
- `images.figure_variables`
- `model_validation.training_and_test_variables`
- `upscaling.variables_upscaling`

## Data Storage Paths

- Processed data:  
  `C:\Users\SNYDERSL\OneDrive - VITO\Documenten\SwathSense\LIAISE\processed_data\flight_dictionaries`
- Metadata:  
  `C:\Users\SNYDERSL\OneDrive - VITO\Documenten\SwathSense\LIAISE\processed_data\metadata`

## Usage

1. Configure the required variables in the respective configuration files.
2. Run the main workflow scripts in order:
   - Data retrieval from FTP
   - Metadata extraction
   - Field generation
   - Model training and validation
   - Upscaling (if needed)


## Notes

- Ensure all file paths and variable settings are correctly specified before running each step.
- Refer to the code comments and configuration files for detailed parameter descriptions.

---

For more details on each step, see the `Project Information` file.
