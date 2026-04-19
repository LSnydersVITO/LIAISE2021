import numpy as np


def remove_outliers_for_curve_fit(residuals, z_threshold, x_values, y_values):
    """
    Remove outliers from curve fitting datasets using the z-score method.

    Parameters:
        residuals (array-like): Residuals of a dataset (observed - predicted values).
        z_threshold (float): Z-score threshold for identifying outliers.
        x_values (array-like): X-values corresponding to the residuals.
        y_values (array-like): Y-values corresponding to the residuals.

    Returns:
        tuple: Updated x_values and y_values with outliers removed.

    Raises:
        ValueError: If residuals, x_values, or y_values are not 1-dimensional arrays/lists.

    Examples:
        >>> residuals = [0.1, 0.5, -0.3, 0.2, -0.1, 0.4]
        >>> x_values = [10, 15, 20, 25, 30, 35]
        >>> y_values = [2.2, 4.8, 6.5, 8.1, 9.9, 12.3]
        >>> z_threshold = 2.0
        >>> x_values_updated, y_values_updated = remove_outliers_for_curve_fit(residuals, z_threshold, x_values, y_values)
    """
    z_scores = np.abs((residuals - np.mean(residuals)) / np.std(residuals))
    outliers = np.where(z_scores > z_threshold)[0]
    x_values_updated = np.delete(x_values, outliers)
    y_values_updated = np.delete(y_values, outliers)
    return x_values_updated, y_values_updated


def covariance_matrix_from_jacobian(jac):
    # Hessian matrix calculation
    hessian_mat = jac.T.dot(jac)

    # Biased covariance matrix The values you provided suggest that the cost function is relatively flat with respect
    # to the 3rd and 4th parameters, as the corresponding entries in the Hessian are 0. This means that the
    # optimization algorithm may have difficulty determining appropriate values for these parameters, as they do not
    # significantly affect the cost function.
    try:
        cov_mat_biased = np.linalg.inv(hessian_mat)

    except:
        try:
            cov_mat_biased = np.linalg.pinv(hessian_mat)
        except:
            cov_mat_biased = None               # todo: check if you can fix this by fixind the jacobian

    return cov_mat_biased


def unbiased_covariance_matrix(biased_covariance_matrix, residuals_vector):
    # Residual Sum of Squares
    rss = np.sum(np.array(residuals_vector) ** 2)
    number_observations = len(residuals_vector)
    number_parameters = len(biased_covariance_matrix)
    bias_factor = rss / (number_observations - number_parameters)
    # Unbiased covariance matrix
    unbiased_covariance_matrix = biased_covariance_matrix * bias_factor

    return unbiased_covariance_matrix


def coefficients_standard_error_from_covariance_matrix(covariance_matrix, coefficient_names):
    # create a new dictionary to store the standard errors of the coefficients
    coef_std_err_dict = {}

    # calculate the standard errors and add them to the dictionary
    coef_std_err = np.sqrt(np.diag(covariance_matrix))

    for i, coef_name in enumerate(coefficient_names):
        coef_std_err_dict[f"{coef_name} std err"] = coef_std_err[i]
    return coef_std_err_dict


def generate_plane_dictionary_from_flight_dictionary(dictionary):
    """
    Generate a dictionary of planes from a flight dictionary.

    This function takes a flight dictionary as input and creates a new dictionary where each day is a key,
    and the corresponding value is a list of planes observed on that day.

    Parameters:
        dictionary (dict): A dictionary containing flight data for each day.
                           {str(day): set(plane1, plane2, ...)}

    Returns:
        dict: A dictionary of planes observed on each day.
              {str(day): list(plane1, plane2, ...)}
    """
    planes = {day: list(dictionary[day]) for day in dictionary}
    return planes


def remove_incomplete_field(field, percentage_threshold=0.05):
    for day, day_dict in field.items():
        for plane, plane_dict in day_dict.items():
            number_of_observations = [0] * 7

            for pixel_name, pixel_dict in plane_dict.items():
                for index, (observation_name, observation) in enumerate(pixel_dict.items()):
                    if observation["BBT"] != 0:
                        number_of_observations[index] += 1

            # Identify incomplete flights and remove the associated observations
            number_of_pixels = 5296 * (1- percentage_threshold)
            indexes_less_than_5296 = [i for i, num in enumerate(number_of_observations) if num < number_of_pixels]
            observations_to_remove = ['Observation ' + str(i + 1) for i in indexes_less_than_5296]
            # Remove the incomplete observations from all pixels
            for pixel_name, pixel_dict in plane_dict.items():
                for obs_name in observations_to_remove:
                    if obs_name in pixel_dict:
                        del pixel_dict[obs_name]

    return field