import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm

from scipy.optimize import curve_fit
from corrections.temporal_corrections.temp_corr_variables import *


def diurnal_temperature_cycle(timestamps, temperatures, maximum_likelihood=False, half_width_cycle=None):
    # initial_guess = np.array([TIME_MAX_TEMP_GUESS, DTC_MIN_TEMP_GUESS, DTC_AMPLITUDE_GUESS, DAY_TIME_LENGTH_GUESS])
    initial_guess = np.array([TIME_MAX_TEMP_GUESS, DTC_MIN_TEMP_GUESS, DTC_AMPLITUDE_GUESS])

    # deviation = np.array(
    #     [TIME_MAX_TEMP_DEVIATION, DTC_MIN_TEMP_DEVIATION, DTC_AMPLITUDE_DEVIATION, DAY_TIME_LENGTH_DEVIATION])
    deviation = np.array(
        [TIME_MAX_TEMP_DEVIATION, DTC_MIN_TEMP_DEVIATION, DTC_AMPLITUDE_DEVIATION])
    dtc_bounds = (initial_guess - deviation, initial_guess + deviation)

    if maximum_likelihood:
        bounds_max_likelihood = []
        for i, guess in enumerate(initial_guess):
            bounds_max_likelihood.append((guess - deviation[i], guess + deviation[i]))
        if half_width_cycle:
            result = minimize(negative_log_likelihood, initial_guess, args=(timestamps, temperatures, half_width_cycle),
                              bounds=bounds_max_likelihood,
                              method='Nelder-Mead')  # possible methods: 'Nelder-Mead', 'L-BFGS-B', 'TNC'
        else:
            result = minimize(negative_log_likelihood, initial_guess, args=(timestamps, temperatures),
                              bounds=bounds_max_likelihood,
                              method='Nelder-Mead')  # possible methods: 'Nelder-Mead', 'L-BFGS-B', 'TNC'
        variables = result['x']
    else:
        if half_width_cycle:
            result = curve_fit(lambda t, t_m, T_0, T_a: diurnal_cycle_function(t, t_m, T_0, T_a, half_width_cycle),
                               timestamps, temperatures, p0=initial_guess,
                               bounds=dtc_bounds, full_output=True, maxfev=1000000)
        else:
            result = curve_fit(diurnal_cycle_function, timestamps, temperatures, p0=initial_guess,
                               bounds=dtc_bounds, full_output=True, maxfev=1000000)
        variables, pcov, infodict, msg, ier = result

    variables = np.append(variables, half_width_cycle)
    return variables


def negative_log_likelihood(params, timestamps, temperatures, known_w=None):
    if known_w:
        diurnal_cycle_function_known_w = lambda t, *args: diurnal_cycle_function(t, *params, known_w)
        predictions = diurnal_cycle_function_known_w(timestamps, *params)
    else:
        predictions = diurnal_cycle_function(timestamps, *params)

    residuals = temperatures - predictions
    # Estimate the scale parameter from the standard deviation of residuals
    scale = np.std(residuals)
    neg_log_likelihood = -np.sum(norm.logpdf(residuals, scale=scale))
    return neg_log_likelihood


def diurnal_cycle_function(t, t_m, T_0, T_a, w):
    """
    The diurnal_cycle_function function takes in four parameters and returns a value based on a cosine function.

    Parameters:

    t : float or numpy array-like: The independent variable, time in hours
    t_m : float: The midpoint time of the diurnal cycle in hours
    T_0 : float: The minimum temperature during the diurnal cycle
    T_a : float: The amplitude of the diurnal temperature cycle
    w : float: The period of the diurnal cycle in hours
    Returns:

    T : float or numpy array-like: The temperature predicted by the diurnal cycle function for the given time t.
    """
    if type(t) is list:
        t = np.array(t)
    return T_0 + T_a * np.cos(np.pi / w * (t - t_m))
