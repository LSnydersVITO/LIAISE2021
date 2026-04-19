from collections import Counter
from shapely.geometry import Polygon

from data_retrieval.general_variables import general_variables_fixed as var_fixed
from data_retrieval.general_variables import general_variables_tuneable as var_tune
from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import *
from utils.arrays import get_pixel_value
import numpy as np
import pandas as pd
import pyproj


# region Conversions
def utm_to_pixel_position(easting, northing, easting_reference, northing_reference, ground_sampling_distance):
    """
    Converts UTM (Universal Transverse Mercator) coordinates to the position of a pixel based on the reference pixel
    (upper left) and pixel size (GSD).

    Args:
        easting (float): The easting UTM coordinate.
        northing (float): The northing UTM coordinate.
        easting_reference (float): The reference easting UTM coordinate. Corresponds to x_pos = 1
        northing_reference (float): The reference northing UTM coordinate. Corresponds to y_pos = 1
        ground_sampling_distance (float): The ground sampling distance (pixel spacing).

    Returns:
        tuple: A tuple containing the x and y pixel positions as integers.
    """
    x_pos = int((easting - easting_reference) / ground_sampling_distance) + 1
    y_pos = int((northing_reference - northing) / ground_sampling_distance) + 1
    return x_pos, y_pos


def pixel_to_utm(easting_ref, northing_ref, ground_sampling_distance, x, y):
    """
    Converts pixel coordinates to UTM (Universal Transverse Mercator) coordinates.

    Args:
        easting_ref (float): The reference easting value. Corresponds to upper left pixel.
        northing_ref (float): The reference northing value. Corresponds to upper left pixel.
        ground_sampling_distance (float): Pixel spacing.
        x (int): The x-coordinate of the pixel in the array. The reference pixel has coordinate x = 1.
        y (int): The y-coordinate of the pixel in the array. The reference pixel has coordinate y = 1.

    Returns:
        tuple: A tuple containing the converted UTM easting and northing values.

    """
    easting = easting_ref + ground_sampling_distance * (x - 1)
    northing = northing_ref - ground_sampling_distance * (y - 1)
    return easting, northing


def order_utm_coordinates(coordinates):
    """
    Normalizes the order of UTM (Universal Transverse Mercator) coordinates to (easting, northing) if reversed.

    Args:
        coordinates (tuple): A tuple containing the UTM coordinates to be normalized.

    Returns:
        tuple: A tuple containing the normalized UTM coordinates in the order (easting, northing).

    Raises:
        ValueError: If the provided coordinates do not match the expected format.

    """
    if len(coordinates) != 2:
        raise ValueError("Expected two UTM coordinates.")

    easting, northing = coordinates

    if northing < easting:
        easting, northing = northing, easting
        print("Coordinates locations are reversed.")

    return easting, northing


def convert_angles_dictionary_to_radians(angles_dict):
    for angle_name, angle_degree in angles_dict.items():
        angles_dict[angle_name] = convert_degrees_to_radians(angle_degree)
    return angles_dict


def convert_degrees_to_radians(angles_degrees):
    angles_rad = np.array(angles_degrees) / 360 * 2 * np.pi
    return angles_rad


def dms_to_decimal(lat_dms, lon_dms):
    """Converts latitude and longitude coordinates from degrees, minutes, and seconds format (DMS) to decimal degrees.

    Args:
        lat_dms (str): The latitude coordinate in DMS format, represented as a string in the format
        "degrees minutes seconds".
        lon_dms (str): The longitude coordinate in DMS format, represented as a string in the format
        "degrees minutes seconds".

    Returns:
        tuple: A tuple containing the converted latitude and longitude coordinates in decimal degrees format.

    """
    degrees_lat, minutes_lat, seconds_lat = map(float,
                                                lat_dms[:-1].split(' ', 2))  # Split the string and convert to floats
    degrees_lon, minutes_lon, seconds_lon = map(float,
                                                lon_dms[:-1].split(' ', 2))  # Split the string and convert to floats
    lat_dms = degrees_lat + minutes_lat / 60 + seconds_lat / 3600  # Calculate the decimal degrees
    lon_dms = degrees_lon + minutes_lon / 60 + seconds_lon / 3600  # Calculate the decimal degrees
    return lat_dms, lon_dms


def latlon_to_utm(lat, lon, DMS=False):
    """
    Converts a coordinate set in (latitude, longitude) format to UTM (Universal Transverse Mercator) format.

    Args:
        lat (float or str): The latitude of the coordinate set, in decimal degrees if `DMS` is `False`, or in the
            format "degrees°minutes'seconds'" if `DMS` is `True`.
        lon (float or str): The longitude of the coordinate set, in decimal degrees if `DMS` is `False`, or in the
            format "degrees°minutes'seconds'" if `DMS` is `True`.
        DMS (bool, optional): If `True`, `lat` and `lon` are assumed to be in degree-minute-second format.
        Defaults to `False`.


    Returns:
        A tuple of two floats representing the northing and easting coordinates of the UTM format of the given
    coordinate set, respectively.

    Raises:
        No exceptions are raised in this function.
    """
    if DMS:
        # Convert DMS coordinates to decimal degrees
        lat, lon = dms_to_decimal(lat, lon)

    # Determine the UTM zone based on the longitude
    utm_zone = int((lon + 180) // 6) + 1
    if lat >= 0:
        utm_proj = pyproj.Proj(proj='utm', zone=utm_zone, ellps='WGS84')
    else:
        utm_proj = pyproj.Proj(proj='utm', zone=utm_zone, ellps='WGS84', south=True)

    # Perform the coordinate transformation
    easting, northing = pyproj.transform(pyproj.Proj(proj='latlong', ellps='WGS84'), utm_proj, lon, lat)

    return easting, northing


def utm_to_latlon(easting, northing, zone_number=31):
    # Define the UTM projection and the WGS84 (latitude and longitude) projection
    utm_proj = pyproj.Proj(proj='utm', zone=zone_number, ellps='WGS84')
    latlon_proj = pyproj.Proj(proj='latlong', datum='WGS84')

    # Convert UTM coordinates to latitude and longitude
    lon, lat = pyproj.transform(utm_proj, latlon_proj, easting, northing)

    return lat, lon


# endregion

# region Obtain coordinates
def get_all_pixel_positions(array, easting_reference, northing_reference, ground_sampling_distance):
    """
    Retrieves the UTM (Universal Transverse Mercator) positions of all pixels in the given array.

    Args:
        array (list): The 2D array representing the pixel values.
        easting_reference (float): The reference easting value. Corresponds to the upper left pixel.
        northing_reference (float): The reference northing value. Corresponds to the upper left pixel.
        ground_sampling_distance (float): The pixel spacing.

    Returns:
        list: A list of tuples containing the UTM easting and northing values for all qualifying pixels.
    """
    positions = []
    for y, row in enumerate(array):
        for x, element in enumerate(row):
            # The pixel value itself is not important here. Just to see whether the pixel has a value.
            if get_pixel_value(array, x, y):
                positions.append(pixel_to_utm(easting_reference, northing_reference, ground_sampling_distance, x, y))
            else:
                pass

    return positions


def get_reference_coordinates_flightline_image(flight_line):
    """
    Retrieves the reference coordinates and pixel size from a dictionary based on an ENVI image.

    Args:
        flight_line (dict): A dictionary representing the flightline image.

    Returns:
        tuple: A tuple containing the reference easting, northing, and pixel size of the flightline image.
    """
    map_info = flight_line[var_fixed.METADATA_STRING][var_fixed.MAP_INFO_STRING]
    easting_reference = float(map_info[var_fixed.EAST_NUMBER_POSITION])
    northing_reference = float(map_info[var_fixed.NORTH_NUMBER_POSITION])
    pixel_size = float(map_info[var_fixed.PIXEL_SIZE_POSITION])

    return easting_reference, northing_reference, pixel_size


def extract_corner_coordinates_by_field_id(excel_file_path, id_number):
    """
    Extracts corner coordinates (x, y) pairs corresponding to a specific 'id_number' of a crop field in an Excel file.

    Args:
        excel_file_path (str): The path to the Excel file containing the data.
        id_number (int): The specific 'id_number' to filter the data by.

    Returns:
        list: A list of (x, y) pairs in UTM coordinates corresponding to the 'id_number'.
    """
    # Read the Excel file
    df = pd.read_excel(excel_file_path)

    # Filter rows by id_number
    filtered_df = df[df['id'] == int(id_number)]

    # Extract (x, y) pairs in WGS84
    x_values = filtered_df['X'].tolist()
    y_values = filtered_df['Y'].tolist()

    # Zip the x and y values to create (x, y) pairs
    coordinates = list(zip(x_values, y_values))

    coordinates_utm = []
    for coordinate_pair in coordinates:
        utm_coordinate_pair = latlon_to_utm(coordinate_pair[1], coordinate_pair[0])
        coordinates_utm.append(utm_coordinate_pair)

    return coordinates_utm


def get_field_lat_lon():
    """Returns the latitude and longitude of the centroid of the field"""
    field_shape = Polygon(extract_corner_coordinates_by_field_id(FIELD_CORNERS_PATH, var_tune.FIELD_ID_NUMBER))
    central_point = field_shape.centroid
    lat, lon = utm_to_latlon(central_point.x, central_point.y)
    return lat, lon


# endregion


def get_number_of_observations(observations_dictionary):
    """
    This function returns a dictionary that maps ground pixels to the number of observations of each ground pixel.

    Args:
        observations_dictionary (dict): A dictionary containing parallel flight lines, where each flight line
        has a separate dictionary.

    Returns:
        dict: A dictionary mapping ground pixels (UTM locations) to the number of observations of each ground pixel.
        The keys of the dictionary are strings of the form "easting northing", and the values are integers.

    """
    redundant_positions = []

    for observation in observations_dictionary:

        easting_reference, northing_reference, pixel_size = get_reference_coordinates_flightline_image(
            observations_dictionary[observation])

        temperature_string = BBT_STRING if BBT_INSTEAD_OF_LST else LST_STRING

        if temperature_string in observations_dictionary[observation]:
            lst_map = observations_dictionary[observation][temperature_string]
            # Get all UTM positions for a single observation and add them to the redundant positions list.
            observation_positions = get_all_pixel_positions(lst_map, easting_reference, northing_reference, pixel_size)

        elif var_fixed.BROADBAND_EMISSIVITY_STRING in observations_dictionary[observation]:
            emissivity_map = observations_dictionary[observation][var_fixed.BROADBAND_EMISSIVITY_STRING]
            # Get all UTM positions for a single observation and add them to the redundant positions list.
            observation_positions = \
                get_all_pixel_positions(emissivity_map, easting_reference, northing_reference, pixel_size)

        else:
            return

        redundant_positions.extend(observation_positions)

    # Count for each position the number of occurrences and place it in a dictionary.
    counted_positions = Counter(redundant_positions)
    return counted_positions
