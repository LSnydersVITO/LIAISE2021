import numpy as np
from matplotlib import pyplot as plt

import utils.coordinates
from data_retrieval.fields import fields_functions
from data_retrieval import general_variables as var_tune, general_variables as var_fixed
from data_retrieval.general_variables import general_variables_tuneable as var_tune, general_variables_fixed as \
    var_fixed
import utils.arrays
import utils.folder_structure
import os
from images.main import show_single_field
from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import BBT_INSTEAD_OF_LST


def create_and_store_field_dictionary(field=None, field_number=None):
    """
    Create and store the field dictionary for the specified field.

    If the field is not specified (None), it will be taken from the variables file.

    Args:
        field_number (int or None, optional): The number of the field. If specified, it will be used to identify the
            field. Defaults to None. If None, the field parameter will determine the field.
        field (str or None): The name of the specific field. If field_number and field None,
            the field will be taken from the variables file.

    Note:
        This function loads campaign data from multiple days, creates a field dictionary based on the specified field's
        boundaries, and then saves the resulting dictionary to the corresponding field folder.
    """

    if field_number:
        field = "field" + str(field_number)

    elif field is None:  # If the field is not specified, take the field form the variables file.
        field = "field" + str(var_tune.FIELD_ID_NUMBER)
        print("No defined field. Therefore, the ", field, " is chosen from the variables file.")

    else:
        field = "field" + str(var_tune.FIELD_ID_NUMBER)

    field_id_number = int(field[5:])
    # Get the boundaries of the specified field from the fixed variables file.
    field_boundaries = utils.coordinates.extract_corner_coordinates_by_field_id(var_fixed.FIELD_CORNERS_PATH,
                                                                                field_id_number)

    # Get the dictionary of campaigns for all days from the fixed variables file.
    campaigns_all_days = var_fixed.CAMPAIGNS_DICTIONARY

    # Process each day's campaign data and create the field dictionary for each campaign.
    for day in campaigns_all_days:
        campaigns_one_day = campaigns_all_days[day]

        flight_folder = var_fixed.PC_FOLDER_PATH_FLIGHT_DICTIONARIES + day

        if BBT_INSTEAD_OF_LST:
            flight_folder = os.path.join(flight_folder, f"BBT_{day}")

        campaign_dict = utils.folder_structure.load_multiple_dictionaries(flight_folder, campaigns_one_day)

        # Get the field dictionary for the current day's campaigns based on the specified field's boundaries.
        field_dictionary = get_field_dictionary_for_multiple_campaigns(campaign_dict, corners=field_boundaries)

        # Build the path to the field folder for the current field.
        field_folder_path = utils.folder_structure.build_field_folder_path_from_flight_folder_path(
            var_fixed.PC_FOLDER_PATH_FLIGHT_DICTIONARIES, field)

        subfolder_name = "BBT" if BBT_INSTEAD_OF_LST else "Observations"
        observations_folder_path = os.path.join(field_folder_path, subfolder_name)

        # Save the field dictionary to the field folder.
        utils.folder_structure.save_multiple_dictionaries_to_folder(field_dictionary, observations_folder_path)

        for plane in campaigns_one_day:
            image_folder_path = os.path.join(observations_folder_path, day, "images", plane)

            first_position = list(field_dictionary[plane].keys())[0]
            observation_keys = list(field_dictionary[plane][first_position].keys())
            for observation in observation_keys:
                add_field_image(field_dictionary, image_folder_path, plane=plane, observation=observation)


def get_field_dictionary_for_multiple_campaigns(campaigns_dictionary, corners=None):
    """
    Generate a dictionary of field observations from multiple campaigns.

    This function processes multiple campaigns (e.g. 1907orbitam is one campaign) and creates a dictionary where each
     campaign is associated with its respective field observations dictionary.

    Args:
        campaigns_dictionary (dict): A dictionary containing campaigns as keys and their respective observations
                                     dictionaries as values.
        corners (list of tuples, optional): The corners of the polygon to filter field observations. If not provided,
                                           the corners in variables will be used.

    Returns:
        dict: A dictionary where each campaign is associated with its corresponding field observations dictionary.
    """
    field_dictionary = {}
    for campaign_flights in campaigns_dictionary:
        field_dictionary[campaign_flights] = get_field_observations_dictionary(campaigns_dictionary[campaign_flights],
                                                                               corners)
    return field_dictionary


def get_field_observations_dictionary(observations_dictionary, corners=None):
    """
    Generate a dictionary of field observations based on the given observations.

    This function calculates the field coordinates and field observations dictionary based on the provided
    observations.

    Parameters:
        observations_dictionary (dict): A dictionary containing observations data.
        corners (list of tuples, optional): The corners of the polygon to filter field observations. If not provided,
                                           the default corners will be used.

    Returns:
        dict: A dictionary containing field coordinates and their respective observations.
    """
    if corners is None:
        corners = utils.coordinates.extract_corner_coordinates_by_field_id(var_fixed.FIELD_CORNERS_PATH,
                                                                           var_tune.FIELD_ID_NUMBER)

    counted_positions = utils.coordinates.get_number_of_observations(observations_dictionary=observations_dictionary)
    field_coordinates = fields_functions.get_coordinates_inside_polygon(corners, counted_positions)
    field_observations = fields_functions.get_field_observations_dictionary(field_coordinates, observations_dictionary)
    return field_observations


def add_field_image(field_dictionary, folder_path, day=None, plane=None, observation=None, emissivity=False,
                    polygons=None):
    """
    Add a field image to a specified folder.

    Parameters:
    - field_dictionary (dict): A dictionary containing field data.
    - folder_path (str): The path to the folder where the image will be saved.
    - day (str, optional): The day information to include in the figure name.
    - polygons (optional): A list of Polygon objects to be plotted on the heatmap. Each
                             polygon should be defined as a sequence of coordinates.

    Returns:
    - None
    """
    # Get the first plane from the field dictionary
    if plane is None:
        plane = list(field_dictionary.keys())[0]

    # Initialize min and max values
    min_bbt = float('inf')
    max_bbt = float('-inf')

    # Iterate through the dictionary
    plane_dict = field_dictionary[plane]
    for pixel, observations in plane_dict.items():
        for _, values in observations.items():
            bbt = values['BBT'] if values['BBT'] else np.nan
            min_bbt = min(min_bbt, bbt)
            max_bbt = max(max_bbt, bbt)

    # Generate the field image using the show_single_field function
    field_image = show_single_field(field_dictionary[plane], observation=observation, emissivity=emissivity,
                                    polygons=polygons, value_range=[min_bbt, max_bbt])

    # Close the Matplotlib figure to prevent it from blocking the code execution
    plt.close()

    # Generate the figure name based on the day and random_plane
    if day:
        figure_name = f"field image ({day} {plane})"
        folder_path = os.path.join(folder_path, day)
    else:
        figure_name = f"field image ({plane})"

    if observation:
        figure_name += str(observation)

    if emissivity:
        figure_name += ' emissivity'

    # Save the figure to the specified folder
    os.makedirs(os.path.dirname(folder_path + "/"), exist_ok=True)
    utils.folder_structure.save_figure(field_image, folder_path, figure_name)
    return
