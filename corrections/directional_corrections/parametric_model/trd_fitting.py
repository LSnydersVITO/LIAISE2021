import numpy as np
import sympy as sy

from scipy.stats import norm
import scipy
from corrections.directional_corrections.dir_variables import *
from corrections.directional_corrections.parametric_model import model as pm


def trd_optimization(initial_parameter_values, bounds, angles, observed_temperatures,
                     variables_str, angles_dict, kernel_dict,
                     geo_param_fixed=True, geo_param=None):
    """
    Perform TRD optimization by minimizing the difference between calculated and observed temperatures.

    Parameters:
        initial_parameter_values (list): List of initial values for the optimization.
        bounds (tuple): Bounds for optimization variables.
        angles (numpy.ndarray): Array with sun-sensor geometries.
        observed_temperatures (numpy.ndarray): Observed temperatures for each observation.
        variables_str (list): List of variable names.
        angles_dict (dict): Dictionary containing observation angles.
        kernel_dict (dict): Dictionary of kernel values.
        geo_param_fixed (bool, optional): Flag indicating whether geo_param is fixed. Defaults to True.
        geo_param (dict, optional): Dictionary of geometric parameters. Defaults to None.

    Returns:
        scipy.optimize.OptimizeResult: Optimization result.
    """

    def negative_log_likelihood(parameters):
        """
        Calculate the negative log likelihood of the observations.

        Parameters:
            parameters (list): List with parameter values.

        Returns:
            float: Negative log likelihood.
        """
        residuals = equations(parameters)
        # Estimate the scale parameter from the standard deviation of residuals
        scale = np.std(residuals)
        neg_log_likelihood = -np.sum(norm.logpdf(residuals, scale=scale))
        return neg_log_likelihood

    def equations(starting_values):
        """
        Calculate the difference between calculated and observed temperatures.

        Calculated temperatures use the kernel values and coefficients as starting values.

        Parameters:
            starting_values (list): List with initial values.

        Returns:
            numpy.ndarray: Differences between calculated and observed temperatures.
        """
        k_iter, b_iter = 0, 0
        values = np.array([])
        starting_values = list(starting_values)

        for observation in range(len(angles)):
            iso_temperature = starting_values[0]
            function = iso_temperature - observed_temperatures[observation]
            index = 0

            for variable in variables_str:
                if "GO" in variable:
                    kernel_name = variable.replace('_coefficient', '')
                    angles_single_observation = {}

                    if geo_param_fixed is True:
                        geo_parameters = geo_param
                    else:
                        geo_parameters = {'b/r': starting_values[variables_str.index('b/r')],
                                          'h/b': starting_values[variables_str.index('h/b')]}

                    for key in angles_dict:
                        angles_single_observation[key] = angles_dict[key][observation]

                    kernel_value = pm.model(angles_single_observation, kernel_name,
                                            parameters=geo_parameters)

                    function += starting_values[variables_str.index(variable)] * kernel_value
                    index += 1
                elif "coefficient" in variable:
                    kernel_value = kernel_dict[KERNELS[index]]
                    function += starting_values[variables_str.index(variable)] * kernel_value[observation]
                    index += 1
                elif "k_iter" in variable:
                    k_iter = starting_values[variables_str.index(variable)]
                elif "b_iter" in variable:
                    b_iter = starting_values[variables_str.index(variable)]

            value = float(eval(str(function), {'exp': sy.exp, 'k': k_iter, 'B': b_iter}))
            values = np.append(values, value)

        return values
    lower_bounds = bounds[0]
    upper_bounds = bounds[1]

    # Combine lower and upper bounds into a list of tuples
    bounds = list(zip(lower_bounds, upper_bounds))
    result = scipy.optimize.minimize(negative_log_likelihood, x0=initial_parameter_values,
                                     bounds=bounds, method='L-BFGS-B')

    # result = scipy.optimize.least_squares(equations, x0=initial_parameter_values, bounds=bounds)

    return result
