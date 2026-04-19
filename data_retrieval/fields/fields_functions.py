from shapely.geometry import Point, Polygon
import numpy as np
import pandas as pd
import os

import utils.coordinates
import utils.arrays as arrays
import utils.time as u_time
from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import *
import utils.folder_structure

temperature_string = BBT_STRING if BBT_INSTEAD_OF_LST else LST_STRING


def get_coordinates_inside_polygon(corners_list, locations_dictionary):
    """
    This function determines whether a set of locations lies within specified corners or not.
    It takes a list of corners and a dictionary of locations and returns a list of UTM coordinates
    that fall within the polygon defined by the corners.

    Args:
        corners_list: A list with UTM coordinates as a tuple. The coordinates are the corners of a polygon.
        locations_dictionary: A dictionary with UTM coordinates as the keys of the dictionary.
                              The keys are strings of the form (utm_i1, utm_j1).
    Returns:
        polygon_list: A list of UTM coordinates [(utm_i1, utm_j1), (utm_i2, utm_j2), ...].
    """
    # Create shapely polygon from corners list
    polygon = Polygon(corners_list)

    # Create list to store polygon points
    polygon_surface_list = []

    # Loop over each location in dictionary
    for coordinates, value in locations_dictionary.items():
        # Convert location to shapely point
        location = Point(coordinates)

        # If location is within polygon, add to polygon_list
        if polygon.contains(location):
            polygon_surface_list.append(coordinates)

    return polygon_surface_list


def get_field_observations_dictionary(field_coordinates, flight_dictionary):
    """
    Returns a dictionary of with the observations for each of the UTM coordinates in the field.

    Args:
        field_coordinates (list): A list of UTM coordinate pairs [(utm_i1, utm_j1), (utm_i2, utm_j2), ...].
        flight_dictionary (dict): A dictionary of flight lines, each containing data for a separate flight line.

    Returns:
        dict: A dictionary mapping each UTM coordinate in the field to a dictionary with the observations. The structure
              of the dictionary is as follows:
              {
                  (utm_i1, utm_j1): observations_dictionary_1,
                  (utm_i2, utm_j2): observations_dictionary_2,
                  ...
              }
              where each observations_dictionary contains the observations with LST, and sun-sensor geometry.

    """
    field_dictionary = {}
    for coordinates in field_coordinates:
        single_location_observations = get_observations_for_location(coordinates, flight_dictionary)
        field_dictionary[coordinates] = get_angles(flight_dictionary, single_location_observations)
    return field_dictionary


def get_observations_for_location(location, dictionary):
    """
    Calculates the LST values for a given UTM location.

    Given the UTM location and a dictionary of parallel flight lines, this function computes the corresponding
    LST values for each of the flight lines. Optionally, it also displays a map of the observations, with the
    specified location indicated.

    Args:
        location (tuple): List of UTM coordinates [northing, easting] for the target location.
        dictionary (dict): Dictionary containing information about the parallel flight lines.

    Returns:
        list: A list of observations for each flight line, where each observation is a tuple containing
              the pixel position (x, y) and the corresponding LST temperature.

    """

    easting, northing = utils.coordinates.order_utm_coordinates(location)
    observations = []

    for i, flight_line in enumerate(dictionary):
        easting_reference, northing_reference, pixel_size = \
            utils.coordinates.get_reference_coordinates_flightline_image(dictionary[flight_line])

        # Determine the position of the location in the image
        x_pos, y_pos = utils.coordinates.utm_to_pixel_position(easting, northing, easting_reference, northing_reference,
                                                               pixel_size)

        if LST_STRING in dictionary[flight_line]:
            temperature = arrays.get_pixel_value(dictionary[flight_line][LST_STRING], x_pos, y_pos)
            observations.append([(x_pos, y_pos), temperature])
        elif BROADBAND_EMISSIVITY_STRING in dictionary[flight_line]:
            broadband_emissivity = arrays.get_pixel_value(dictionary[flight_line][BROADBAND_EMISSIVITY_STRING], x_pos,
                                                          y_pos)
            observations.append([(x_pos, y_pos), broadband_emissivity])

        elif BBT_STRING in dictionary[flight_line]:
            broadband_emissivity = arrays.get_pixel_value(dictionary[flight_line][BBT_STRING], x_pos,
                                                          y_pos)
            observations.append([(x_pos, y_pos), broadband_emissivity])

    return observations


def get_angles(dictionary, pixel_observations):
    """
    Calculate the view angles corresponding to the observations and return a new dictionary with these values.

    Args:
        dictionary (dict): A dictionary file generated by the `AccessFtpServer.ipynb` script.
        pixel_observations (list): A list of observations, where each observation is a list in the format:
                                  [(x, y), temperature].

    Returns:
        dict: A dictionary with the calculated view angles for each observation, structured as follows:
        {
            "Observation 1": {
                "x": x1,
                "y": y1,
                "Temperature": temperature1,
                "View zenith angle": view_zenith_angle1,
                "View azimuth angle": view_azimuth_angle1,
                "Solar zenith angle": solar_zenith_angle1,
                "Solar azimuth angle": solar_azimuth_angle1
            },
            ...
            "Observation n": {
                "x": xn,
                "y": yn,
                "Temperature": temperaturen,
                "View zenith angle": view_zenith_anglen,
                "View azimuth angle": view_azimuth_anglen,
                "Solar zenith angle": solar_zenith_anglen,
                "Solar azimuth angle": solar_azimuth_anglen
            }
        }

    """

    dictionary_observations_angles = {}

    for observation_nr, observation in enumerate(pixel_observations, start=1):
        (column, row), observed_temperature = observation

        # If the pixel does not contain a temperature value, the view angles are not important.
        if not observed_temperature:
            view_zenith_angle = False
            view_azimuth_angle = False
        else:
            view_zenith_angle = dictionary[observation_nr][VIEW_ZENITH_ANGLE_STRING][row - 1][column - 1]
            view_azimuth_angle = dictionary[observation_nr][VIEW_AZIMUTH_ANGLE_STRING][row - 1][column - 1]

        temperature_key = BBT_STRING if BBT_INSTEAD_OF_LST else LST_STRING
        dictionary_observations_angles["Observation " + str(observation_nr)] = \
            {X_STRING: column,
             Y_STRING: row,
             temperature_key: observed_temperature,
             VIEW_ZENITH_ANGLE_STRING: view_zenith_angle,
             VIEW_AZIMUTH_ANGLE_STRING: view_azimuth_angle,
             SOLAR_ZENITH_ANGLE_STRING: dictionary[observation_nr][SOLAR_ZENITH_ANGLE_STRING],
             SOLAR_AZIMUTH_ANGLE_STRING: dictionary[observation_nr][SOLAR_AZIMUTH_ANGLE_STRING],
             TIME_STRING: u_time.filename_to_datetime(dictionary[observation_nr][FILENAME_STRING])
             }

    return dictionary_observations_angles


def extract_data(crop_field):
    """
    Extract data from the given crop_field.

    Parameters:
    - crop_field (dictionary): contains the observations of temperature at different coordinates

    Returns:
    - zenith_angles (list): list of zenith angles in degrees
    - azimuth_angles (list): list of azimuth angles in degrees
    - observed_lst (list): list of temperature values
    """
    observed_lst = []
    zenith_angles = []
    azimuth_angles = []
    solar_azimuth_angles = []
    solar_zenith_angles = []
    observation_numbers = []
    for key_coordinates in crop_field:
        observation_number = 1  # Initialize observation count for current key_coordinates
        for observation in crop_field[key_coordinates]:
            observed_lst.append(crop_field[key_coordinates][observation][temperature_string])
            zenith_angles.append(abs(crop_field[key_coordinates][observation][VIEW_ZENITH_ANGLE_STRING]))
            azimuth_angles.append(crop_field[key_coordinates][observation][VIEW_AZIMUTH_ANGLE_STRING])
            solar_azimuth_angles.append(crop_field[key_coordinates][observation][SOLAR_AZIMUTH_ANGLE_STRING])
            solar_zenith_angles.append(crop_field[key_coordinates][observation][SOLAR_ZENITH_ANGLE_STRING])
            observation_numbers.append(observation_number)  # Increment observation count for current key_coordinates
            observation_number += 1

    return zenith_angles, azimuth_angles, observed_lst, solar_zenith_angles, solar_azimuth_angles, observation_numbers


def get_mean_field_temperatures_and_angles(field_dictionary, median_temperature_instead_of_mean=False):
    """
       Calculate mean field temperatures and associated angles.

       This function calculates the mean values of land surface temperature (LST) and associated angles
       across multiple days and planes within a crop field.

       Args:
           field_dictionary (dict): A dictionary containing data for different days and planes in the crop field.
               The dictionary should have the following structure:
               {
                   day1: {
                       plane1: {
                           'View zenith angle': {observation1: value1, observation2: value2, ...},
                           'Solar zenith angle': {observation1: value1, observation2: value2, ...},
                           'View azimuth angle': {observation1: value1, observation2: value2, ...},
                           'Solar azimuth angle': {observation1: value1, observation2: value2, ...},
                           'Temperature': {observation1: value1, observation2: value2, ...}
                       },
                       plane2: {...},
                       ...
                   },
                   day2: {...},
                   ...
               }

           median_temperature_instead_of_mean: if True the median field temperatures are used instead of the mean
            field temperatures. If False, the mean field temperatures are used. Default is True.

       Returns:
           tuple: A tuple containing two lists:
               - A list of observed land surface temperatures for each observation across days and planes.
               - A list of arrays with shape (n_observations, 4), containing the View Zenith Angle (vza),
                 Solar Zenith Angle (sza), View Azimuth Angle (vaa), and Solar Azimuth Angle (saa) in degrees.
    """

    angles_all_days, temperatures_all_days = [], []
    for day in field_dictionary:
        for plane in field_dictionary[day]:
            _, mean_field_angles, mean_field_temperatures = get_mean_field_values_single_plane(
                field_dictionary[day][plane], median_temperature_instead_of_mean=median_temperature_instead_of_mean)
            angles_all_days.extend(mean_field_angles)
            temperatures_all_days.extend(mean_field_temperatures)
    return temperatures_all_days, angles_all_days


def get_mean_field_values_single_plane(crop_field,
                                       median_temperature_instead_of_mean=False):
    # TODO: improve function readability once functional
    """
    Calculate mean field values of land surface temperature (LST) and associated angles.

    This function calculates the mean values of land surface temperature (LST) and associated angles
    for a given crop field. The input 'crop_field' should be a dictionary containing data for different
    observations in the field. The data dictionary should have the following keys:
        - 'View zenith angle': Dictionary containing View Zenith Angle (vza) in degrees for each observation.
        - 'Solar zenith angle': Dictionary containing Solar Zenith Angle (sza) in degrees for each observation.
        - 'View azimuth angle': Dictionary containing View Azimuth Angle (vaa) in degrees for each observation.
        - 'Solar azimuth angle': Dictionary containing Solar Azimuth Angle (saa) in degrees for each observation.
        - 'Temperature': Dictionary containing observed land surface temperatures for each observation.

    Arguments:
        crop_field (dict): A dictionary containing data for different observations in the crop field.
        median_temperature_instead_of_mean (bool): If True, the median temperature is calculated.
                                                   If False, the mean temperature is calculated. Default is False.

    Returns:
        tuple: A tuple of three items:
            1. dict: A dictionary containing the mean values for each metric in the crop field.
                      The keys are metric names (e.g., 'Temperature', 'View zenith angle', etc.), and
                      the values are dictionaries with observation identifiers as keys and mean values
                      as values.
            2. list: A list of arrays with shape (n_observations, 4), containing the View Zenith Angle (vza),
                     Solar Zenith Angle (sza), View Azimuth Angle (vaa), and Solar Azimuth Angle (saa) in degrees.
            3. list: A list containing the observed land surface temperatures for each observation.

    Note:
        - The input 'crop_field' should contain valid numeric values for each metric, and the number of observations
          should be consistent across all metrics.
        - Invalid or missing values (e.g., NaN or 0) in the 'Temperature' and angle-related metrics will be excluded
          from the calculations.

    Example:
        # Define inputs
        crop_field_data = {
            'View zenith angle': {observation1: 30.0, observation2: 40.0, ...},
            'Solar zenith angle': {observation1: 20.0, observation2: 50.0, ...},
            'View azimuth angle': {observation1: 180.0, observation2: 220.0, ...},
            'Solar azimuth angle': {observation1: 120.0, observation2: 250.0, ...},
            'Temperature': {observation1: 25.0, observation2: 26.5, ...},
        }

        # Calculate mean field values
        mean_values, angles, observed_temperatures = get_mean_field_values(crop_field_data)
    """
    temperature_string_name = BBT_STRING if BBT_INSTEAD_OF_LST else LST_STRING

    def convert_data(data_structure):
        """
        Converts raw data into the format required by other functions.

        :param data_structure: dictionary containing the raw data. The dictionary should have the following keys:
        'View zenith angle': dictionary of shape (n_observations,), where n_observations is the number of observations
        made.
        Contains the View Zenith Angle (vza) in degrees. 'Solar zenith angle': dictionary of shape (n_observations,),
        where n_observations is the number of observations made. Contains the Solar Zenith Angle (sza) in degrees.
        'View azimuth angle': dictionary of shape (n_observations,), where n_observations is the number of
        observations made. Contains the View Azimuth Angle (vaa) in degrees. 'Solar azimuth angle': dictionary of
        shape (n_observations,), where n_observations is the number of observations made. Contains the Solar Azimuth
        Angle (saa) in degrees. 'Temperature': dictionary of shape (n_observations,), containing the observed land
        surface temperatures.

        :return: a tuple of two items:
            - a list of arrays with shape (n_observations, 4), containing the View Zenith Angle (vza),
             Solar Zenith Angle (sza),View Azimuth Angle (vaa), and Solar Azimuth Angle (saa) in degrees.
            - a list of n_observations containing the observed land surface temperatures.
        """
        angles = []
        observed_temperatures = []

        for observation_ in data_structure[list(data_structure.keys())[0]]:
            if pd.isna(data_structure[temperature_string_name][observation_]):
                print("No observation")
                pass
            else:
                angles.append(
                    [np.abs(data_structure[VIEW_ZENITH_ANGLE_STRING][observation_]),
                     data_structure[SOLAR_ZENITH_ANGLE_STRING][observation_],
                     data_structure[VIEW_AZIMUTH_ANGLE_STRING][observation_],  #TODO check whether to remove this by replacing it with utils.arrays.change_perspective_from_satellite_to_pixel(field)
                     data_structure[SOLAR_AZIMUTH_ANGLE_STRING][observation_]])
                observed_temperatures.append(data_structure[temperature_string_name][observation_])

        return angles, observed_temperatures

    metrics = [temperature_string_name,
               VIEW_ZENITH_ANGLE_STRING,
               VIEW_AZIMUTH_ANGLE_STRING,
               SOLAR_ZENITH_ANGLE_STRING,
               SOLAR_AZIMUTH_ANGLE_STRING]

    data = {}
    for metric in metrics:
        means = {}
        for observation in crop_field[list(crop_field.keys())[0]]:
            values = [crop_field[position][observation][metric] for position in crop_field]
            if median_temperature_instead_of_mean and metric == temperature_string_name:
                means[observation] = np.median([value for value in values if value != 0])
            else:
                means[observation] = np.mean([value for value in values if value != 0])
            data[metric] = means

    angles_correct_format, observed_temperatures_correct_format = convert_data(data)

    return data, angles_correct_format, observed_temperatures_correct_format


def convert_mean_field_angles_list_to_dictionary(mean_angles_degrees):
    """
    Convert a list of mean field angles from degrees to radians.

    Parameters:
        mean_angles_degrees (list): List of mean field angles in degrees.

    Returns:
        dict: Dictionary containing converted angles in radians for each angle type.
    """

    angles_rad = utils.coordinates.convert_degrees_to_radians(mean_angles_degrees)
    angles_rad_dict = {VIEW_ZENITH_ANGLE_STRING: angles_rad[:, 0],
                       SOLAR_ZENITH_ANGLE_STRING: angles_rad[:, 1],
                       VIEW_AZIMUTH_ANGLE_STRING: angles_rad[:, 2],
                       SOLAR_AZIMUTH_ANGLE_STRING: angles_rad[:, 3]}
    return angles_rad_dict


def get_field_state_temperature_differences(field_state1, field_state2):
    """
     Calculate temperature differences between two field states and their mean absolute difference.

     This function computes the temperature differences between two sets of field states and calculates
     the mean absolute temperature difference across all observations.

     Args:
         field_state1 (dict): First field state with temperature observations.
         field_state2 (dict): Second field state with temperature observations.

     Returns:
         tuple: A tuple containing:
             - field_difference (dict): Temperature differences between the two field states.
             - t_differences (list): List of individual temperature differences.
             - mean_absolute_t_difference (float): Mean absolute temperature difference.
     """
    t_differences = []
    field_difference = {}

    temperature_string_name = BBT_STRING if BBT_INSTEAD_OF_LST else LST_STRING

    for day in field_state1:
        field_difference[day] = {}
        for plane in field_state1[day]:
            field_difference[day][plane] = {}
            for location in field_state1[day][plane]:
                field_difference[day][plane][location] = {}
                for observation in field_state1[day][plane][location]:
                    field_difference[day][plane][location][observation] = field_state1[day][plane][location][
                        observation]
                    temperature_1 = field_state1[day][plane][location][observation][temperature_string_name]
                    temperature_2 = field_state2[day][plane][location][observation][temperature_string_name]

                    # Calculate the temperature difference between two field states
                    field_difference[day][plane][location][observation][
                        temperature_string_name] = temperature_1 - temperature_2
                    t_differences.append(temperature_1 - temperature_2)

    mean_absolute_t_difference = np.mean(np.abs(t_differences))

    return field_difference, t_differences, mean_absolute_t_difference


def save_field_dictionary(field_dictionary, folder_path):
    """
    Save a dictionary of field data to a specified folder using pickle.

    Args:
        field_dictionary (dict): A nested dictionary containing field data.
                                Format: {day: {plane: plane_dictionary, ...}, ...}
        folder_path (str): The path to the folder where the data should be saved.

    Returns:
        None
    """
    # Iterate through days and planes in the field_dictionary
    for day, field in field_dictionary.items():
        for plane, plane_dictionary in field.items():
            # Save each plane's data using pickle in the specified folder
            save_path = os.path.join(folder_path, day)
            utils.folder_structure.save_dictionary_pickle(plane_dictionary, save_path, plane)
    return
