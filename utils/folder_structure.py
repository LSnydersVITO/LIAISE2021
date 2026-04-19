import os
import pickle
from datetime import datetime
import re

from data_retrieval.general_variables import general_variables_tuneable
from data_retrieval.ftp_data_retrieval.variables.ftp_tuneable_variables import CAMPAIGN
from corrections.directional_corrections.dir_variables import *
from corrections.directional_corrections.dir_cor import estimate_temperatures
from statistics.goodness_of_fit import goodness_of_fit
from images.main import trd_plot, dtc_plots_multiple_days
from data_retrieval.fields.fields_functions import get_mean_field_temperatures_and_angles
from model_validation.training_and_test_variables import *

import utils
import utils.arrays
import matplotlib.pyplot as plt
from variables import *
import numpy as np
from utils.arrays import change_perspective_from_satellite_to_pixel


def build_field_folder_path_from_flight_folder_path(flight_folder, field):
    """
    Build the path to a specific field folder for data accessed from the flight folder.

    Args:
        flight_folder (str): The path of the flight folder containing.
        field (str): The name of the specific field.

    Returns:
        str: The complete path to the specified field folder.
    """
    # Remove "flight_dictionaries/" from the string and add "fields/" to the string
    folder_name = flight_folder.replace("flight_dictionaries/", "fields/")

    # Add the field name to the string
    field_folder_path = folder_name + field

    return field_folder_path


def get_field_data(field_path, days_and_planes):
    """
    Load crop field data and metadata for multiple flights from pickle files.

    This function loads crop field data and corresponding metadata from pickle files
    stored in the specified `field_path`. The data is organized in a nested dictionary
    structure, where the outer dictionary keys represent days and the inner dictionary
    keys represent planes.

    Parameters:
        field_path (str): The path to the folder containing flight data and metadata files.
        days_and_planes (dict): A dictionary with days as keys and lists of planes as values.
                                Example: {'day1': ['plane1', 'plane2'], 'day2': ['plane3', 'plane4']}

    Returns:
        tuple: A tuple containing two dictionaries.
        1. flights_dictionary (dict): A nested dictionary containing crop field data for each day and plane.
                                      Structure: {day: {plane: crop_field_flight_observations, ...}, ...}
        2. metadata_flights_dictionary (dict): A nested dictionary containing metadata for each day and plane.
                                               Structure: {day: {plane: metadata_dictionary, ...}, ...}

    Note:
        - The `days_and_planes` dictionary should have the appropriate day and plane information
          to construct valid file paths for the pickle files.
        - The loaded data will be stored in dictionaries where days and planes are keys to easily access the data.
        - Ensure that the pickle files contain valid crop field data and metadata dictionaries.

    Example:
        # Load crop field data and metadata from the default folder and filenames
        field_path = "/path/to/field_data"
        days_and_planes = {'220721': ['planeA', 'planeB'], '190721': ['planeC', 'planeD']}
        field_data, metadata = get_field_data(field_path, days_and_planes)
    """
    flights_dictionary = {}
    metadata_flights_dictionary = {}

    for day in days_and_planes:
        flights_dictionary[day] = {}
        metadata_flights_dictionary[day] = {}

        for plane in days_and_planes[day]:
            # construct file paths for the pickle files
            if 'upscaled' in field_path:
                path = field_path + "/" + day + "/" + plane
            else:
                path = field_path + "/" + day + "/" + day[:4] + plane

            meta_path = META_FOLDER_PATH + "/" + day + "/" + day[:4] + plane

            # load crop field data from the pickle file
            crop_field_flight_observations = load_dictionary_pickle(path)
            metadata_dictionary = load_dictionary_pickle(meta_path)

            # add data to dictionaries
            flights_dictionary[day][plane] = crop_field_flight_observations
            metadata_flights_dictionary[day][plane] = metadata_dictionary

    # The original data shows the angles from the perspective of the satellite. Needs to change to pixel perspective.
    fields_pixel_perspective = change_perspective_from_satellite_to_pixel(flights_dictionary)

    return fields_pixel_perspective, metadata_flights_dictionary


def remove_files_with_string(string, safety_button=True):
    """
    Removes files in the current directory that contain a specific string.

    Args:
        string (str): The specific string to search for in file names.
        safety_button (bool, optional): If True, skips file deletion and prints a message.
            Defaults to True.

    Returns:
        None
    """
    current_dir = os.getcwd()
    files = os.listdir(current_dir)

    # Create a list of matching files that contain the specified string
    matching_files = [file for file in files if string in file]
    count = len(matching_files)

    if safety_button:
        # If safety_button is enabled, skip file deletion and print a message
        print(f"Skipping deletion of {count} file(s). Safety button is enabled. "
              f"Set safety_button = False to delete files")
        return

    for file in matching_files:
        # Remove each matching file
        os.remove(os.path.join(current_dir, file))
        print(f"File '{file}' removed.")

    return


def exclude_sections(content):
    lines = content.split('\n')
    result = []
    include_section = True
    exclude_start = "# DO NOT INCLUDE IN SAVE TEXT FILES"
    exclude_end = "# DO NOT INCLUDE IN SAVE TEXT FILES (end)"

    for line in lines:
        if exclude_start in line and exclude_end in line:
            include_section = not include_section
            continue
        elif exclude_start in line:
            include_section = False
            continue
        elif exclude_end in line:
            include_section = True
            continue

        if include_section:
            result.append(line)

    return '\n'.join(result)


# region Load data
def load_multiple_dictionaries(pc_folder_path=None, campaigns=None, sub_folder=None):
    """
    Load multiple campaign dictionaries from pickled files.

    This function loads multiple campaign dictionaries from pickled files stored in a specified folder path.
    If the folder path or the list of campaigns is not provided, default values will be used.

    Parameters:
        pc_folder_path (str, optional): The path to the folder where the campaign dictionaries are stored.
            If not provided, the default folder path from general_variables_tuneable.FOLDER_PATH_PROCESSED_DATA will be
            used.
        campaigns (list[str], optional): A list of campaign filenames (without path) to load the dictionaries for.
            If not provided, the default list from general_variables_tuneable.CAMPAIGN_PC_FILENAMES will be used.
        sub_folder (str, optional): This is the subfolder that is added to the folder path.

    Returns:
        dict: A dictionary containing the loaded campaign dictionaries, where the keys are the campaign filenames,
        and the values are the corresponding campaign dictionaries.

    Example:
        # Load campaign dictionaries from the default folder and filenames
        result_dict = load_multiple_dictionaries()

        # Load campaign dictionaries from a specific folder and filenames
        custom_folder = '/path/to/custom/folder'
        custom_campaigns = ['campaign1.pkl', 'campaign2.pkl']
        result_dict = load_multiple_dictionaries(pc_folder_path=custom_folder, campaigns=custom_campaigns)
    """
    campaigns_dict = {}

    if pc_folder_path is None:
        pc_folder_path = general_variables_tuneable.FOLDER_PATH_PROCESSED_DATA
    if campaigns is None:
        campaigns = general_variables_tuneable.CAMPAIGN_PC_FILENAMES

    if sub_folder:
        pc_folder_path = os.path.join(pc_folder_path, sub_folder)

    for campaign in campaigns:
        campaign_dict = load_dictionary_pickle(pc_folder_path + '/' + campaign)
        campaigns_dict[campaign] = campaign_dict

    return campaigns_dict


def load_dictionary_pickle(file_path=None):
    """
    Loads a pickle file and returns its contents as a dictionary.

    Args:
        file_path (str): The path of the pickle file.

    Returns:
        dict: The dictionary loaded from the pickle file.
    """
    if file_path is None:
        file_path = general_variables_tuneable.FOLDER_PATH_PROCESSED_DATA + r"/Observations/" + CAMPAIGN

    with open(file_path, 'rb') as file:
        data = pickle.load(file)
    return data


def load_pickle_figure(file_path):
    """
    Load a Matplotlib figure object from a pickle file.

    Args:
        file_path (str): The path to the pickle file containing the figure.

    Returns:
        matplotlib.figure.Figure: The loaded figure object.
    """
    with open(file_path) as file:
        figure = pickle.load(file)
    return figure


def load_text_script(file_path):
    with open(file_path, 'r') as file:
        data = file.read()
    return data


def extract_coefficients(training_data_filepath):
    """
    Extracts parametric model coefficients from a text file and returns them as a dictionary.

    Args:
        training_data_filepath (str): The path to the text file containing the coefficients.

    Returns:
        dict: A dictionary containing the extracted coefficients as key-value pairs.
    """
    coefficients = {}
    data = load_text_script(file_path=training_data_filepath)

    # Extract the section containing parametric model coefficients
    coefficient_section = data.split('parametric model coefficients:', 1)[-1].split('DTC model coefficients')[0]
    lines = coefficient_section.split('\n')

    for line in lines:
        parts = line.strip().split(': ')
        if len(parts) == 2:
            coefficient_name = parts[0]
            coefficient_value = float(parts[1])
            coefficients[coefficient_name] = coefficient_value

    return coefficients


def extract_dtc_coefficients(training_data_filepath):
    # Read the text file
    data = load_text_script(file_path=training_data_filepath)

    # Use regular expressions to extract dates and coefficients
    dtc_matches = re.findall(r'The DTC model coefficients of (\d+) are:\n([\d.\n]+)', data)

    # Create a dictionary to store the coefficients
    dtc_coefficients = {}

    # Process the matches and populate the dictionary
    for date, coeffs_str in dtc_matches:
        coeffs = [float(coeff) for coeff in coeffs_str.split('\n') if coeff.strip()]
        dtc_coefficients[date] = tuple(coeffs)

    return dtc_coefficients


# endregion


# region Save data
def save_all_script_variables_to_text_file(folder_path):
    """
    Save variables from multiple script files into a combined text file.

    Args:
        folder_path (str): The path to the folder where the output file will be saved.

    Returns:
        None
    """
    # List of script filenames to extract variables from
    script_files = [GENERAL_VARIABLES_FOLDER_PATH,
                    TRD_VARIABLES,
                    DTC_VARIABLES,
                    FIGURE_VARIABLES_FOLDER_PATH,
                    DATA_RETRIEVAL_TUNEABLE_VARIABLES_FOLDER_PATH,
                    DATA_RETRIEVAL_FIXED_VARIABLES_FOLDER_PATH
                    ]

    combined_variables = ""

    # Get the current date and time
    current_datetime = datetime.now().strftime("%d %m %Y %H:%M:%S")
    combined_variables += f"Current Date and Time: {current_datetime}\n\n"

    # Read and concatenate variables from script files
    for file_name in script_files:
        with open(file_name, 'r') as script_file:
            script_content = script_file.read()
            script_content = exclude_sections(script_content)
            combined_variables += script_content.strip() + '\n\n\n'  # Add three newline characters between scripts

    # Specify the output file path in the destination folder
    output_file_path = os.path.join(folder_path, 'script_variables_simulation.txt')

    # Write the combined variables to the output file
    with open(output_file_path, 'w') as variables_file:
        variables_file.write(combined_variables)

    print(f"Script variables saved to: {output_file_path}")


def save_multiple_dictionaries_to_folder(dictionary, folder_path):
    for filename in dictionary:
        date = f'{filename[:4]}21'
        observations_date_folder_path = os.path.join(folder_path, date)
        save_dictionary_pickle(dictionary[filename], observations_date_folder_path, filename)


def save_dictionary_pickle(dictionary, folder_path, filename):
    """
    Saves a dictionary as a pickle file in the specified folder path.

    If the folder path doesn't exist, it will be created. If the folder path
    already exists, the pickle file will be saved in the existing folder.

    Args:
        dictionary (dict): The dictionary to be saved as a pickle file.
        folder_path (str): The path of the folder where the pickle file should be saved.
        filename (str): The name of the pickle file.

    Returns:
        None
    """
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        print(f"Created folder: {folder_path}")

    file_path = os.path.join(folder_path, filename)
    with open(file_path, 'wb') as file:
        pickle.dump(dictionary, file)
        print(f"Saved dictionary to: {file_path}")

    return


def save_simulation(trd_coefficients, dtc_parameters, field_before_directional_correction, corrected_field):
    """
    Save simulation results, figures, and statistics for the given TRD coefficients and DTC parameters.

    Args:
        trd_coefficients: Coefficients for TRD calculations.
        dtc_parameters (dict): Dictionary of DTC parameters.
        field_before_directional_correction: Original field data before correction.
        corrected_field: Field data after directional correction.

    Returns:
        None
    """
    # Generate a folder path for the simulation based on KERNELS and days
    kernel_simulation_folder = "_".join(KERNELS)
    training_days = '_'.join(corrected_field.keys())
    simulation_folder = os.path.join(kernel_simulation_folder, "training", training_days)

    folder_path = os.path.join(FOLDER_FIELDS_PATH, FIELD, MODELS_FOLDER, simulation_folder)
    os.makedirs(folder_path, exist_ok=True)  # Create the simulation folder if it doesn't exist

    # Save all script variables to a text file within the simulation folder
    utils.folder_structure.save_all_script_variables_to_text_file(folder_path)

    # Save coefficients to a text file
    # save_coefficients_to_file(trd_coefficients, dtc_parameters, folder_path)

    # Estimate TRD temperatures
    trd_temperatures, _ = estimate_temperatures(trd_coefficients)

    # Generate and save TRD plot
    trd_plot(trd_temperatures)
    save_figure(plt.gcf(), folder_path, 'trd_figure')  # Close the figure to release memory

    # Generate and save DTC figures-> write separate function (save_figure(figure, folder_path, name)
    dtc_plots_multiple_days(dtc_parameters)
    save_figure(plt.gcf(), folder_path, 'dtc_figure')

    # save statistics report
    corrected_temperatures, angles = get_mean_field_temperatures_and_angles(corrected_field)
    original_temperatures, angles = get_mean_field_temperatures_and_angles(field_before_directional_correction)

    if len(original_temperatures) != len(corrected_temperatures):
        exit("code is not well written")

    residuals = corrected_temperatures - np.mean(corrected_temperatures)
    original_deviation = original_temperatures - np.mean(original_temperatures)

    max_abs_bias, r_squared, rmse = goodness_of_fit(residuals, original_temperatures)  # TODO check if this is correct
    rmse_before_correction = utils.arrays.calculate_rmse(original_deviation)
    print(f"Maximum absolute bias: {max_abs_bias}")
    print(f"R²: {r_squared}")
    print(f"RMSE before directional correction: {rmse_before_correction}")
    print(f"RMSE after directional correction: {rmse}")
    save_coefficients_to_file(trd_coefficients, dtc_parameters, folder_path, max_abs_bias, r_squared,
                              rmse_before_correction, rmse)

    return


def save_coefficients_to_file(trd_coefficients, dtc_parameters, folder_path, max_abs_bias, r_squared,
                              rmse_before_correction, rmse):
    """
    Print and save TRD coefficients, DTC parameters, and statistics to a text file.

    Args:
        trd_coefficients (dict): Dictionary of TRD coefficients.
        dtc_parameters (dict): Dictionary of DTC parameters.
        folder_path (str): The path to the folder where the text file should be saved.
        max_abs_bias (float): Maximum absolute bias value.
        r_squared (float): R-squared value.
        rmse_before_correction (float): RMSE before directional correction value.
        rmse (float): RMSE value.

    Returns:
        None
    """
    trd_coefficients_text = "The parameteric model coefficients are:\n"
    for coefficient_name, coefficient in trd_coefficients.items():
        trd_coefficients_text += f"{coefficient_name}: {coefficient}\n"
    trd_coefficients_text += "\n"

    dtc_parameters_text = ""
    for day, day_observations in dtc_parameters.items():
        dtc_parameters_text += f"The DTC model coefficients of {day} are:\n"
        for parameter in day_observations["dtc parameters"]:
            dtc_parameters_text += f"{parameter:}\n"
        dtc_parameters_text += "\n"

    stats_text = (
        f"Maximum absolute bias: {max_abs_bias}\n"
        f"R²: {r_squared}\n"
        f"RMSE before directional correction: {rmse_before_correction}\n"
        f"RMSE after directional correction: {rmse}\n"
    )

    with open(os.path.join(folder_path, 'coefficients.txt'), 'w') as coeff_file:
        coeff_file.write(trd_coefficients_text)
        coeff_file.write(dtc_parameters_text)
        coeff_file.write(stats_text)


def save_figure(figure, folder_path, name, generate_pickle=False):
    """
    Save a figure as both a PNG image and a Python figure file.

    Args:
        figure: The Matplotlib figure to save.
        folder_path (str): The path to the folder where the figure should be saved.
        name (str): The base name for the figure files.
        generate_pickle (bool): If True, pickle file is also saved. Default is False.

    Returns:
        None
    """
    os.makedirs(os.path.dirname(folder_path), exist_ok=True)

    # Save the figure as PNG
    png_path = os.path.join(folder_path, name + '.png')
    figure.savefig(png_path, dpi=300)

    if generate_pickle:
        # Save the figure as a Python figure file (Pickle)
        pkl_path = os.path.join(folder_path, name + '.pkl')
        with open(pkl_path, 'wb') as figure_file:
            pickle.dump(figure, figure_file)


def save_test_results(stats, figures):
    # Generate a folder path for the simulation based on KERNELS
    simulation_folder = "_".join(KERNELS)
    training_days = '_'.join(DAYS_AND_PLANES.keys())
    folder_name = 'test_day' + str(TEST_DAY) + '__training_days' + training_days
    folder_path = os.path.join(FOLDER_FIELDS_PATH, FIELD, MODELS_FOLDER, simulation_folder, "Test", folder_name)
    os.makedirs(folder_path, exist_ok=True)  # Create the simulation folder if it doesn't exist

    # Save all script variables to a text file within the simulation folder
    utils.folder_structure.save_test_data_script_variables_to_text_file(folder_path)

    folder_path_figures = os.path.join(folder_path, "figures")
    os.makedirs(folder_path_figures, exist_ok=True)
    # save simulation coefficients and statistics: DTC, TRD, statistics

    save_coefficients_to_file(stats["trd coefficients"],
                              stats["dtc coefficients"],
                              folder_path,
                              stats["maximum absolute bias"],
                              stats["R²"],
                              stats["RMSE before correction"],
                              stats["RMSE after correction"])

    for day in figures:
        for plane in figures[day]:
            save_figure(figures[day][plane]["polar plot"], folder_path_figures, f"polar plot {day} {plane}")
            save_figure(figures[day][plane]["temperature plot"], folder_path_figures, f"temperature plot {day} {plane}")
    return


def save_test_data_script_variables_to_text_file(folder_path):
    # Open test data variables
    with open(TEST_DATA_VARIABLES_FOLDER_PATH, 'r') as script_file:
        test_data_script_variables = script_file.read()

    # open training data script variables:
    training_data_script_variables = load_text_script(TRAINING_DATA_SETTINGS_FILEPATH)

    # Only select those that matter

    # Combine them into a new variables script
    combined_variables = test_data_script_variables + '\n\n' + training_data_script_variables

    # Specify the output file path in the destination folder
    output_file_path = os.path.join(folder_path, 'script_variables_training_data_simulation.txt')

    # Write the combined variables to the output file
    with open(output_file_path, 'w') as variables_file:
        variables_file.write(combined_variables)
    #
    print(f"Script variables saved to: {output_file_path}")

    return
# endregion
