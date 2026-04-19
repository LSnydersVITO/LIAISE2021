import numpy as np
import utils.arrays
from data_retrieval.fields.fields_functions import get_mean_field_temperatures_and_angles


def compare_two_dictionaries(field_before_directional_correction, corrected_field):
    # TODO: check if these dictionaries contain the same dates/planes
    """
    Compare two dictionaries of field data and calculate metrics related to their temperature values.

    Args:
        field_before_directional_correction (dict): Dictionary containing original field data.
        corrected_field (dict): Dictionary containing corrected field data.

    Returns:
        tuple: A tuple containing the calculated metrics: max_abs_bias, r_squared, rmse_original, and rmse_new.
    """

    # Extract mean temperatures and angles from the corrected field
    corrected_temperatures, angles = get_mean_field_temperatures_and_angles(corrected_field)

    # Extract mean temperatures and angles from the original field
    original_temperatures, angles = get_mean_field_temperatures_and_angles(field_before_directional_correction)

    # Check if the lengths of the temperature arrays match
    if len(original_temperatures) != len(corrected_temperatures):
        exit("Code is not well written")

    # Calculate residuals and original deviations
    residuals = corrected_temperatures - np.mean(corrected_temperatures)
    original_deviation = original_temperatures - np.mean(original_temperatures)

    # Calculate RMSE for the original deviation
    rmse_original = utils.arrays.calculate_rmse(original_deviation)

    # Calculate goodness-of-fit metrics
    max_abs_bias, r_squared, rmse_new = goodness_of_fit(residuals, original_temperatures)
    return max_abs_bias, r_squared, rmse_original, rmse_new


def goodness_of_fit(residuals, original_data):
    """
    Calculate various measures of goodness of fit for TRD modeling.

    Parameters
    ----------
    residuals : list
        List of residuals (differences between observed and estimated values).
    original_data : list
        List of estimated values.

    Returns
    -------
    tuple
        Three goodness of fit measures:

        - maximum_absolute_bias (float): The largest absolute value of the residuals, indicating maximum bias.
        - r_squared (float): Coefficient of determination (R-squared), representing the explained variability
          in the observed data by the model.
        - rmse (float): Root Mean Squared Error (RMSE), measuring the average discrepancy between observed and estimated
         temperatures.
    """
    # Remove NaN and zero values from the lists
    residuals, original_data, _ = utils.arrays.remove_zeros_from_lists(residuals, original_data)
    residuals, original_data = utils.arrays.remove_nans_from_lists(residuals, original_data)

    residuals = np.array(residuals)
    original_data = np.array(original_data)

    # Calculate maximum absolute bias, R-squared, and RMSE
    maximum_absolute_bias = utils.arrays.max_abs_bias(residuals)
    r_squared = utils.arrays.r_squared(residuals, original_data)
    rmse = utils.arrays.calculate_rmse(residuals)

    return maximum_absolute_bias, r_squared, rmse
