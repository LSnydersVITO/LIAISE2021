from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import *
import math


def pixel_shapes_to_dictionary(pixel_shapes):
    """convert from list to pixel shapes dictionary"""

    pixel_shapes_dict = {}
    for number, shape in enumerate(pixel_shapes, start=1):
        pixel_shapes_dict[f"Pixel {number}"] = shape

    return pixel_shapes_dict


def upscaled_pixel_angles(dictionary, upscaled_pixel):
    """
    Extracts angle data for the most central pixel around an upscaled pixel.

    This function calculates the most central pixel location relative to an upscaled pixel's centroid.
    It then extracts angle data (view zenith angle, view azimuth angle, solar zenith angle, solar azimuth angle,
     and time) for the most central pixel and returns it in a dictionary.

    Args:
        dictionary (dict): A dictionary containing pixel data, where keys are pixel locations (tuples),
                           and values are dictionaries containing angle data.
        upscaled_pixel (Polygon): An upscaled pixel represented as a Polygon object.

    Returns:
        dict: A dictionary containing angle data (view zenith angle, view azimuth angle, solar zenith angle,
              solar azimuth angle, and time) for the most central pixel.

    """
    # Calculate the centroid of the upscaled pixel
    central_position = upscaled_pixel.centroid

    # Find the location of the most central pixel by minimizing the distance to the centroid
    most_central_pixel_location = min(dictionary.keys(),
                                      key=lambda key: math.dist(key, (central_position.x, central_position.y)))

    # Initialize the dictionary to store the extracted angle data
    upscaled_angles_dict = {}

    # Extract angle data for each observation and store it in the upscaled_angles_dict
    for observation, observation_dict in dictionary[most_central_pixel_location].items():
        upscaled_angles_dict[observation] = \
            {VIEW_ZENITH_ANGLE_STRING: observation_dict[VIEW_ZENITH_ANGLE_STRING],
             VIEW_AZIMUTH_ANGLE_STRING: observation_dict[VIEW_AZIMUTH_ANGLE_STRING],
             SOLAR_ZENITH_ANGLE_STRING: observation_dict[SOLAR_ZENITH_ANGLE_STRING],
             SOLAR_AZIMUTH_ANGLE_STRING: observation_dict[SOLAR_AZIMUTH_ANGLE_STRING],
             TIME_STRING: observation_dict[TIME_STRING]}

    return upscaled_angles_dict


def combine_bbt_and_angles_dictionaries(upscaled_bbt, centroid_angles):
    """
    Combine dictionaries containing upscaled broadband brightness temperatures (BBT) and angle data.

    This function takes two dictionaries, one containing upscaled broadband brightness temperatures (BBT)
    and the other containing angle data (view zenith angle, view azimuth angle, solar zenith angle,
    solar azimuth angle, and time). It combines these dictionaries by associating each observation in the BBT
    dictionary with its corresponding angle data from the centroid_angles dictionary.

    Args:
        upscaled_bbt (dict): A dictionary containing upscaled broadband brightness temperatures (BBT),
                             where keys are observation names and values are BBT values.
        centroid_angles (dict): A dictionary containing angle data for the most central pixel,
                                where keys are observation names and values are dictionaries containing angle data.

    Returns:
        dict: A combined dictionary where each observation contains both BBT data and angle data.

    """
    # Initialize the combined dictionary
    combined_dict = {}

    # Iterate through observations in the upscaled BBT dictionary
    for observation in upscaled_bbt:
        # Get the BBT value for the current observation
        upscaled_bbt_observation = upscaled_bbt[observation]

        # Get the centroid angle data for the current observation
        centroid_angles_observation = centroid_angles[observation]

        # Combine BBT data and centroid angle data for the current observation
        combined_dict[observation] = {BBT_STRING: upscaled_bbt_observation, **centroid_angles_observation}

    return combined_dict
