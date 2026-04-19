from shapely.geometry import Polygon, Point

from utils.folder_structure import *
import utils.coordinates
from upscaling import field_pixels
from data_retrieval.general_variables import general_variables_fixed as \
    var_fixed
from data_retrieval.fields.main import add_field_image
from data_retrieval.fields.fields_functions import save_field_dictionary
from upscaling.variables_upscaling import *
from images.main import plot_upscaled_lst
from upscaling.structure_upscaled_dictionary import upscaled_pixel_angles, combine_bbt_and_angles_dictionaries


# Define resolution


def upscale_pixels_to_one_pixel_lst(land_surface_temperatures, emissivities):
    """
    Upscale pixel values to a single pixel value based on land surface temperatures and emissivities.

    Parameters:
        land_surface_temperatures (list or np.array): List of land surface temperature values for each pixel.
        emissivities (list or np.array): List of emissivity values for each pixel.

    Returns:
        float: The upscaled land surface temperature value for the large pixel.

    Note:
        This function takes lists or NumPy arrays of land surface temperatures and emissivities for individual pixels.
        It calculates the upscaled land surface temperature for a large pixel by considering the fourth power of
        temperatures, emissivity, and the mean values of both. This function assumes that both input lists have the
        same length and correspond to the same pixels.
    """

    # Filter out NaN, False, and zero values for calculations
    valid_temperatures = np.array(land_surface_temperatures)[~(np.isnan(land_surface_temperatures) |
                                                               (np.array(land_surface_temperatures) == 0) |
                                                               (np.array(land_surface_temperatures) is False))]

    valid_emissivities = np.array(emissivities)[~(np.isnan(emissivities) |
                                                  (np.array(emissivities) == 0) |
                                                  (np.array(emissivities) is False))]

    # Check if there are enough valid values. The threshold is 10% of the pixels that are absent
    if len(valid_temperatures) < 0.90 * len(land_surface_temperatures):
        print("Too many non-value pixels. Upscaling not performed.")
        return np.nan

    # Calculate pixel radiations using NumPy for efficiency with valid values
    pixel_radiations = valid_temperatures ** 4 * valid_emissivities

    mean_radiation = np.mean(pixel_radiations)

    # Calculate the mean emissivity directly from the provided valid emissivities
    mean_emissivity = np.mean(valid_emissivities)

    # Calculate the upscaled land surface temperature value for the large pixel
    land_surface_temperature_large_pixel = (1 / mean_emissivity * mean_radiation) ** (1 / 4)

    return land_surface_temperature_large_pixel


def upscale_pixels_to_one_pixel_bbt(broadband_brightness_temperatures):
    """
    Upscale pixel values to a single pixel value based on broadband brightness temperatures.

    Parameters:
        broadband_brightness_temperatures (list or np.array): List of broadband brightness temperature values for each
         pixel.

    Returns:
        float: The upscaled broadband brightness temperature value for the large pixel.

    Note:
        This function takes lists or NumPy arrays of broadband brightness temperatures for individual pixels. It
    calculates the upscaled broadband brightness temperature for a large pixel by considering the fourth power of
    temperatures and the mean value of the fourth powers. This function assumes that the input list corresponds to
    the pixels.

    If there are too many non-value pixels (NaN, False, or zero values), upscaling is not performed, and False is
    returned.
    """

    # Filter out NaN, False, and zero values for calculations
    valid_temperatures = np.array(broadband_brightness_temperatures)[~(np.isnan(broadband_brightness_temperatures) |
                                                                       (np.array(
                                                                           broadband_brightness_temperatures) == 0) |
                                                                       (np.array(broadband_brightness_temperatures) is
                                                                        False))]

    # Check if there are enough valid values. The threshold is 10% of the pixels that are absent
    if len(valid_temperatures) < 0.90 * len(broadband_brightness_temperatures):
        print("Too many non-value pixels. Upscaling not performed.")
        return np.nan

    # Calculate pixel radiations using NumPy for efficiency with valid values
    pixel_radiations = valid_temperatures ** 4
    mean_radiation = np.mean(pixel_radiations)

    # Calculate the upscaled land surface temperature value for the large pixel
    land_surface_temperature_large_pixel = mean_radiation ** (1 / 4)

    return land_surface_temperature_large_pixel


def get_upscaled_observations(temperature_plane, large_pixel):
    """
    Get upscaled observations within a large pixel.

    Parameters:
        temperature_plane (dict): A dictionary mapping coordinates to temperature observations for each
                                                pixel.
        large_pixel (Polygon): The shape of the large pixel.

    Returns:
        dict: A dictionary mapping observation names to their upscaled values within the large pixel.

    Note:
        This function iterates over each coordinate in the provided field data, checks if the coordinate is included
        within the large pixel shape, and calculates upscaled observations for each observation type within the large
        pixel.
    """

    included_coordinates = []

    # Iterate over each coordinate in the field data and check inclusion in the large pixel
    for coordinate in temperature_plane:
        point = Point(coordinate[0], coordinate[1])
        if large_pixel.contains(point):
            included_coordinates.append(coordinate)

    bbt_large_pixel_dictionary = {}

    # Iterate over observation types (e.g., different times)
    for observation in list(temperature_plane[list(included_coordinates)[0]].keys()):
        observation_temperatures = []

        # Collect temperatures for each coordinate within the large pixel
        for coordinates_in_large_pixel in included_coordinates:
            observation_temperatures.append(
                temperature_plane[coordinates_in_large_pixel][observation][var_fixed.BBT_STRING])

        # Upscale the observations for the current observation type within the large pixel
        upscaled_bbt = upscale_pixels_to_one_pixel_bbt(observation_temperatures)
        bbt_large_pixel_dictionary[observation] = upscaled_bbt

    angles_dictionary = upscaled_pixel_angles(temperature_plane, large_pixel)
    large_pixel_dictionary = combine_bbt_and_angles_dictionaries(bbt_large_pixel_dictionary, angles_dictionary)

    return large_pixel_dictionary


def upscale_plane_observations(land_surface_temperature_plane, large_pixels):
    """
    Upscale observations for a plane of land surface temperature data within large pixels.

    Parameters:
        land_surface_temperature_plane (dict): A dictionary mapping coordinates to temperature observations for each
                                                pixel.
        large_pixels (list of Polygon): A list of large pixel shapes.

    Returns:
        dict: A dictionary mapping pixel numbers to dictionaries of upscaled observations within each large pixel.

    Note:
        This function iterates over a plane of land surface temperature data, processes observations within each
        large pixel, and returns a dictionary of upscaled observations for each large pixel.
    """

    plane_upscaled_pixels = {}
    pixel_nr = 0

    # Iterate over each large pixel
    for large_pixel in large_pixels:
        pixel_nr += 1

        # Get upscaled observations for the current large pixel
        upscaled_observations = get_upscaled_observations(land_surface_temperature_plane, large_pixel)

        # Store upscaled observations in the result dictionary
        plane_upscaled_pixels[f"Pixel {pixel_nr}"] = upscaled_observations

    return plane_upscaled_pixels


def upscale_field_dictionary(field_dictionary, large_pixels):
    """
    Upscale observations for a field dictionary of land surface temperature data within large pixels.

    Parameters:
        field_dictionary (dict): A dictionary mapping days to dictionaries of land surface temperature observations
            for different planes.
        large_pixels (list of Polygon): A list of large pixel shapes.

    Returns:
        dict: A dictionary mapping days to dictionaries of upscaled observations within each large pixel.

    Note:
        This function iterates over a field dictionary, processes observations within each large pixel for each day
        and plane, and returns a dictionary of upscaled observations for each large pixel.
    """

    upscaled_field_dictionary = {}

    # Iterate over each day and plane in the field dictionary
    for day, planes in field_dictionary.items():
        upscaled_field_dictionary[day] = {}

        for plane in planes:
            # Get upscaled observations for the current day and plane
            upscaled_observations = upscale_plane_observations(field_dictionary[day][plane], large_pixels)

            # Store upscaled observations in the result dictionary
            upscaled_field_dictionary[day][plane] = upscaled_observations

    return upscaled_field_dictionary


def change_field_resolution(field_number=None):
    """
    Change the resolution of temperature data within a specified field.

    This function calculates the upscaled land surface temperature values for a field based on its defined resolution.
    It retrieves the field's boundaries, determines the pixel squares to upscale, and collects temperature
    data for the specified field. The data is then upscaled to the desired resolution.

    Args:
        field_number (int, optional): The number of the field for which resolution needs to be changed.
            If not provided, the default field number (FIELD_ID_NUMBER) is used.

    Returns:
        tuple: A tuple containing:
            - dict: A dictionary mapping days to dictionaries of upscaled observations within each large pixel.
            - dict: A dictionary containing the original field data.
            - list: A list of pixel squares used for upscaling.

    """
    if field_number is None:
        field_number = FIELD_ID_NUMBER

    # Get the boundaries of the specified field from the fixed variables file.
    field_shape = Polygon(utils.coordinates.extract_corner_coordinates_by_field_id(FIELD_CORNERS_PATH, field_number))

    # Find pixel squares for upscaling based on the field shape and resolution
    pixels_squares = field_pixels.find_pixel_squares_for_upscaling(field_shape, RESOLUTION)

    if field_number:
        field_bbt_path = FIELD_BBT_PATH.replace(FIELD_ID_NUMBER, field_number)
    else:
        field_bbt_path = FIELD_BBT_PATH

    # Retrieve field data for land surface temperatures
    field_dictionary, metadata = get_field_data(field_path=field_bbt_path, days_and_planes=DAYS_AND_PLANES)

    # Upscale the field data to the desired resolution
    lst_upscaled = upscale_field_dictionary(field_dictionary, pixels_squares)

    return lst_upscaled, field_dictionary, pixels_squares


def save_upscaled_simulation(lst_upscaled, original_field_dict, large_pixels, field_number=None):
    """
    Save the results of an upscaled simulation.

    This function saves various components of the upscaled simulation results, including large pixel shapes,
    upscaled field data, and images with polygons outlining the field.

    Args:
        lst_upscaled (dict): A dictionary mapping days to dictionaries of upscaled observations within each large pixel.
        original_field_dict (dict): A dictionary containing the original field data.
        large_pixels (list): A list of pixel shapes used for upscaling.
        field_number (int, optional): The number of the field for which the simulation results are saved.
            If not provided, the default field number (FIELD_ID_NUMBER) is used.

    """
    if field_number:
        upscaling_folder_path = UPSCALING_FOLDER_PATH.replace(FIELD_ID_NUMBER, field_number)
    else:
        upscaling_folder_path = UPSCALING_FOLDER_PATH

    # Save the large pixels as a pickle file
    save_dictionary_pickle(large_pixels, upscaling_folder_path, PIXEL_SHAPES_FILE_NAME)

    # Save the upscaled field data
    save_field_dictionary(lst_upscaled, upscaling_folder_path)

    # Get a random day from the original field dictionary to save the field image with polygons
    for day in lst_upscaled:
        for plane in lst_upscaled[day]:
            image_folder_path = os.path.join(upscaling_folder_path, day, "images", plane)

            try:
                first_position = list(lst_upscaled[day][plane].keys())[0]

            except:
                print("The selected field is too small for upscaling to the desired resolution.")
                return

            observation_keys = list(lst_upscaled[day][plane][first_position].keys())
            for observation in observation_keys:
                add_field_image(original_field_dict[day], image_folder_path, plane=plane, observation=observation,
                                polygons=large_pixels)
                figure = plot_upscaled_lst(lst_upscaled[day][plane], large_pixels, observation)
                save_figure(figure, image_folder_path, f"Upscaled field pixels {observation}")
                plt.close(figure)

    return
