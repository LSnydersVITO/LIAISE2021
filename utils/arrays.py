from scipy import stats
import numpy as np
from data_retrieval.general_variables.general_variables_fixed import VIEW_AZIMUTH_ANGLE_OFFSET, \
    VIEW_AZIMUTH_ANGLE_STRING, VIEW_ZENITH_ANGLE_STRING


def get_pixel_value(pixel_map, column, row):
    """
    This function checks the value of a pixel in a 2D map. The columns and rows have an index number starting from 1.

    Args:
        pixel_map: a 2D map of pixels.
        column: the j-coordinate of the pixel in the matrix. The orientation is from left (j=1) to right.
        row: the i-coordinate of the pixel in the matrix. The orientation is from top (i=1) to bottom.

    Returns:
         z: the value of the pixel at position (x, y) in `pixel_map`. If the position is not in the map,
            or if the value at the position is 'nan', then `z` is False.

    """
    column_max = len(pixel_map[0])
    row_max = len(pixel_map)
    if column < 1 or column > column_max:
        column = "column outside image"
    if row < 1 or row > row_max:
        row = "row outside image"

    if column != "column outside image" and row != "row outside image":
        # subtract 1 from row and column because of python convention (rows and columns start at zero instead at one).
        if str(pixel_map[int(row - 1), int(column - 1)]) == "nan":
            z = False
        else:
            z = pixel_map[int(row - 1), int(column - 1)]
    else:
        z = False
    return z


def replace_background_with_nan(image):
    """
        Replaces the background value in the image array with NaN (None).

        The background value is determined as the mode (most frequent value) of the image array.
        All occurrences of the background value in the image array are replaced with NaN.

        Args:
            image (ndarray): The input image array.

        Returns:
            ndarray: The image array with the background value replaced with NaN.

        """
    background_value = stats.mode(np.ravel(image))
    image[image == int(background_value[0])] = None
    return image


def remove_nans_from_lists(list_1, list_2):
    """
    Removes NaN values from two lists simultaneously and returns the filtered lists.

    This function takes two lists, `list_1` and `list_2`, and iterates through `list_1`
    to find NaN (Not-a-Number) values. For each non-NaN value found in `list_1`,
    the corresponding element from `list_2` is also included in the filtered result.

    Parameters:
        list_1 (list): The first list containing numerical data, including NaN values.
        list_2 (list): The second list containing data corresponding to `list_1`,
                       where each element corresponds to the same index in `list_1`.

    Returns:
        tuple: A tuple containing two filtered lists, `list_1_copy` and `list_2_copy`.
               `list_1_copy` contains non-NaN values from `list_1`, and `list_2_copy`
               contains the corresponding elements from `list_2`.

    Example:
        list_1 = [10, 20, np.nan, 30, np.nan, 40]
        list_2 = ['A', 'B', 'C', 'D', 'E', 'F']
        filtered_list_1, filtered_list_2 = remove_nan_values(list_1, list_2)

        # filtered_list_1: [10, 20, 30, 40]
        # filtered_list_2: ['A', 'B', 'D', 'F']

    Note:
        - Both `list_1` and `list_2` must have the same length, and their elements
          should correspond to each other in the desired way.
        - If `list_1` or `list_2` is empty or contains no non-NaN values, the
          function will return empty lists for both `list_1_copy` and `list_2_copy`.
    """
    list_1_copy = []
    list_2_copy = []
    for index in range(len(list_1)):
        if not np.isnan(list_1[index]):
            list_1_copy.append(list_1[index])
            list_2_copy.append(list_2[index])
    return list_1_copy, list_2_copy


def remove_falses_from_lists(list_1, list_2):
    """
    Removes False values from two lists simultaneously and returns the filtered lists.

    This function takes two lists, `list_1` and `list_2`, and iterates through `list_1`
    to find False values. For each non-False value found in `list_1`,
    the corresponding element from `list_2` is also included in the filtered result.

    Parameters:
        list_1 (list): The first list containing numerical data, including False values.
        list_2 (list): The second list containing data corresponding to `list_1`,
                       where each element corresponds to the same index in `list_1`.

    Returns:
        tuple: A tuple containing two filtered lists, `list_1_copy` and `list_2_copy`.
               `list_1_copy` contains non-False values from `list_1`, and `list_2_copy`
               contains the corresponding elements from `list_2`.

    Example:
        list_1 = [10, 20, False, 30, False, 40]
        list_2 = ['A', 'B', 'C', 'D', 'E', 'F']
        filtered_list_1, filtered_list_2 = remove_false_values(list_1, list_2)

        # filtered_list_1: [10, 20, 30, 40]
        # filtered_list_2: ['A', 'B', 'D', 'F']

    Note:
        - Both `list_1` and `list_2` must have the same length, and their elements
          should correspond to each other in the desired way.
        - If `list_1` or `list_2` is empty or contains no non-False values, the
          function will return empty lists for both `list_1_copy` and `list_2_copy`.
    """
    list_1_copy = []
    list_2_copy = []
    for index in range(len(list_1)):
        if list_1[index] is not False:
            list_1_copy.append(list_1[index])
            list_2_copy.append(list_2[index])
    return list_1_copy, list_2_copy


def remove_zeros_from_lists(list_1, list_2):
    """
    Removes zero values from two lists simultaneously and returns the filtered lists.

    This function takes two lists, `list_1` and `list_2`, and iterates through `list_1`
    to find zero values. For each non-zero value found in `list_1`, the corresponding
    element from `list_2` is also included in the filtered result.

    Parameters:
        list_1 (list): The first list containing numerical data, including zero values.
        list_2 (list): The second list containing data corresponding to `list_1`,
                       where each element corresponds to the same index in `list_1`.

    Returns:
        tuple: A tuple containing two filtered lists, `list_1_copy` and `list_2_copy`.
               `list_1_copy` contains non-zero values from `list_1`, and `list_2_copy`
               contains the corresponding elements from `list_2`.

    Example:
        list_1 = [10, 20, 0, 30, 0, 40]
        list_2 = ['A', 'B', 'C', 'D', 'E', 'F']
        filtered_list_1, filtered_list_2 = remove_zeros_from_lists(list_1, list_2)

        # filtered_list_1: [10, 20, 30, 40]
        # filtered_list_2: ['A', 'B', 'D', 'F']

    Note:
        - Both `list_1` and `list_2` must have the same length, and their elements
          should correspond to each other in the desired way.
        - If `list_1` or `list_2` is empty or contains no non-zero values, the
          function will return empty lists for both `list_1_copy` and `list_2_copy`.

    """
    list_1_copy = []
    list_2_copy = []
    zero_indexes = []
    for index in range(len(list_1)):
        if list_1[index] != 0:
            list_1_copy.append(list_1[index])
            list_2_copy.append(list_2[index])
        else:
            zero_indexes.append(index)

    return list_1_copy, list_2_copy, zero_indexes


def max_abs_bias(residuals):
    return max(abs(residuals))


def calculate_rmse(residuals):
    ss_res = sum(residual * residual for residual in residuals)
    rmse = np.sqrt(ss_res / len(residuals))
    return rmse


def r_squared(residuals, observed_results):
    """
    Calculate the coefficient of determination (R-squared) from observed results and residuals.

    Args:
        residuals (array-like): Array of residuals (observed results - estimated results).
        observed_results (array-like): Array of observed results.

    Returns:
        float: Coefficient of determination (R-squared) value.
    """

    # Calculate the mean of observed results
    mean_temperature = np.mean(observed_results)

    # Calculate the sum of squared residuals (ss_res) and total sum of squares (ss_tot)
    ss_res = sum(residual * residual for residual in residuals)
    ss_tot = sum((observed_result - mean_temperature) ** 2 for observed_result in observed_results)

    # Calculate and return the coefficient of determination (R-squared)
    R_squared = 1 - (ss_res / ss_tot)

    return R_squared


def change_perspective_from_satellite_to_pixel(field):
    """
    Change the view angles in a nested dictionary from satellite perspective to pixel perspective.

    :param field: A nested dictionary containing satellite view angles.
    :return: The modified nested dictionary.
    """
    for day, planes in field.items():
        for plane, locations in planes.items():
            for location, observations in locations.items():
                for observation, pixel_data in observations.items():
                    pixel_data[VIEW_ZENITH_ANGLE_STRING] = pixel_data[VIEW_ZENITH_ANGLE_STRING]
                    if pixel_data[VIEW_AZIMUTH_ANGLE_STRING] < 180:
                        pixel_data[VIEW_AZIMUTH_ANGLE_STRING] += VIEW_AZIMUTH_ANGLE_OFFSET
                    else:
                        pixel_data[VIEW_AZIMUTH_ANGLE_STRING] -= VIEW_AZIMUTH_ANGLE_OFFSET

    return field
