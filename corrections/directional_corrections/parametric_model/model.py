import numpy as np
import sympy as sy
from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import *

# lognormal: Indicates whether the model takes into account lognormal behaviour of parameters. This is important to determine statistics
lognormal = True  # This affects: RL and Chen


def set_init_coefficients(temperatures, kernel_names, relative_temperature=False, geometric_parameters=None):
    """
    This function sets the initial coefficients for the given temperature and kernel names. It returns the list of variables,
    initial values, and the bounds for these variables. The variables and their initial values are based on the specified
    kernel names. The bounds for each variable are also set according to the type of the kernel.

    Parameters:
    temperatures (list): A list of temperature values.
    kernel_names (list): A list of kernel names. The supported kernels are "vin_base", "vin_hot", "rl", "lsf", "lsf_adapted", "chen", "chen_relative_correction",
    "rossthick", "rossthin", "lisparser", "lidenser", "GOg", "GO2", "GO3", and "GO4".

    Returns:
    variables (list): A list of the variables used in the calculations.
    init (list): A list of the initial values for the variables.
    lst_bounds (tuple): A tuple of lower and upper bounds for the variables.

    """

    if relative_temperature:
        init = [0]
        lst_bounds = [[-10 ** (-100)], [10 ** (-100)]]
        variables = ["isotropic_temperature"]
    else:
        init = [np.mean(temperatures)]
        lst_bounds = ([float(init[0]) - 150], [float(init[0]) + 150])
        variables = ["isotropic_temperature"]

    for kernel in kernel_names:

        # Add 'b/r' and 'h/b' as parameter in case we use a GO model. Avoid including it multiple times.
        # canopy is assumed as ellipsoid of which horizontal radius, vertical radius and height of crown center are r,b, and h, respectively
        if "GO" in kernel and 'b/r' not in variables and geometric_parameters is None:
            variables.append('b/r')  # vertical/horizontal radius
            init.append(1)
            lst_bounds[0].append(1)
            lst_bounds[1].append(1.5)
            variables.append('h/b')
            init.append(1)
            lst_bounds[0].append(1)
            lst_bounds[1].append(1.001)

        if kernel == "vin_base":
            variables.append('vin_base_coefficient')
            init.append(1)
            lst_bounds[0].append(-50)
            lst_bounds[1].append(50)
        elif kernel == "vin_hot":
            variables.append('vin_hot_coefficient')
            init.append(1)
            lst_bounds[0].append(0)
            lst_bounds[1].append(100)
        elif kernel == "rl":
            # coefficient
            variables.append('rl_coefficient')
            init.append(1)
            lst_bounds[0].append(0)
            lst_bounds[1].append(100)
            # hotspot value
            variables.append('k_iter')
            if lognormal:
                init.append(1)
                lst_bounds[0].append(-10)
                # lst_bounds[1].append(0.7)
                lst_bounds[1].append(10**10)
            else:
                init.append(1)
                lst_bounds[0].append(10 ** (-15))  # Hotspot width can't be negative
                # lst_bounds[1].append(5)
                lst_bounds[1].append(10**10)
        elif kernel == "lsf":
            variables.append('lsf_coefficient')
            init.append(1)
            lst_bounds[0].append(-500)
            lst_bounds[1].append(500)
            # Normalized LSF such that it's comparable with Vinnikov
        elif kernel == "lsf_adapted":
            variables.append('lsf_adapted_coefficient')
            init.append(-20)
            lst_bounds[0].append(-50)
            lst_bounds[1].append(50)
        elif kernel == "chen" or kernel == "chen_relative_correction":
            # coefficient
            variables.append('chen_coefficient')
            init.append(4)
            lst_bounds[0].append(0)
            lst_bounds[1].append(100)
            # hotspot value
            variables.append('b_iter')
            if lognormal:
                init.append(0.1)
                lst_bounds[0].append(-2.3)
                lst_bounds[1].append(-.7)
            else:
                init.append(0.1)
                lst_bounds[0].append(0.005)
                lst_bounds[1].append(0.2)
        elif kernel == "rossthick":
            variables.append('rossthick_coefficient')
            init.append(1)
            lst_bounds[0].append(0)
            lst_bounds[1].append(100)
        elif kernel == "rossthin":
            variables.append('rossthin_coefficient')
            init.append(1)
            lst_bounds[0].append(0)
            lst_bounds[1].append(100)
        elif kernel == "lisparser":
            variables.append('lisparser_coefficient')
            init.append(1)
            lst_bounds[0].append(0)
            lst_bounds[1].append(100)
        elif kernel == "lidenser":
            variables.append('lidenser_coefficient')
            init.append(1)
            lst_bounds[0].append(0)
            lst_bounds[1].append(100)
        elif kernel == "GO_base":
            variables.append(
                'GO_base_coefficient')  # = 1/2 (Radiation sunlit vegetation + Radiation shaded vegetation) - Radiation shaded soil
            init.append(-10)
            lst_bounds[0].append(-200)
            lst_bounds[1].append(
                0)  # can't be positive: Radiation shaded soil is even higher than Radiation sunlit vegetation
        elif kernel == "GO_hot":
            variables.append('GO_hot_coefficient')  # = Radiation shaded soil - Radiation sunlit soil
            init.append(-1)
            lst_bounds[0].append(-50)
            lst_bounds[1].append(0)  # can't be positive #
        elif kernel == "GO_complex":  # This should be the smallest coefficient
            variables.append('GO_complex_coefficient')  # = Radiation sunlit vegetation - Radiation shaded vegetation
            init.append(1)
            lst_bounds[0].append(0)  # can't be negative
            lst_bounds[1].append(10)

    return variables, init, lst_bounds


def geometricParameters(theta_v, theta_s, delta_phi, parameters):
    """
    Calculate geometric properties for kernel derivation. The function computes the crown ellipsoid's accent view and solar zenith angles, the accent view and solar coefficients, and the overlap height.

    Parameters:
    theta_v (list): List of view zenith angles.
    theta_s (list): List of solar zenith angles.
    delta_phi (list): List of relative azimuth angles.
    parameters (dict, optional): Dictionary with parameters. If None, default values will be used. The parameters are:
        'b/r' (float): Ratio between vertical and horizontal radius of crown ellipsoid.
        'h/b' (float): Ratio between height to centre and vertical radius of crown ellipsoid.

    Returns:
    tuple: Tuple containing 4 values:
        cos_eta_accent (ndarray): Accent cosine of illumination and observation angles.
        a_v (ndarray): Accent view coefficients.
        a_s (ndarray): Accent solar coefficients.
        oh (ndarray): Overlap height.
    """
    if parameters:
        br_ratio = parameters['b/r']
        hb_ratio = parameters['h/b']
    else:
        # vertical radius/ horizontal radius tree crown
        # br_ratio = 1.75
        br_ratio = 1
        # crown center height / vertical radius : minimally 1
        # hb_ratio = 2
        hb_ratio = 1

    theta_v_accent = np.arctan(br_ratio * np.tan(theta_v))
    theta_s_accent = np.arctan(br_ratio * np.tan(theta_s))
    a_v = 1 / np.cos(theta_v_accent)
    a_s = 1 / np.cos(theta_s_accent)

    cos_eta_accent = np.cos(theta_s_accent) * np.cos(theta_v_accent) + np.sin(theta_s_accent) * np.sin(
        theta_v_accent) * np.cos(delta_phi)
    d = np.sqrt(np.power(np.tan(theta_s_accent), 2) + np.power(np.tan(theta_v_accent), 2) - 2 * np.tan(
        theta_s_accent) * np.tan(theta_v_accent) * np.cos(delta_phi))
    t1 = np.sqrt(np.power(d, 2)
                 + np.power(np.tan(theta_s_accent) * np.tan(theta_v_accent) * np.sin(delta_phi), 2))
    t2 = 1 / np.cos(theta_s_accent) + 1 / np.cos(theta_v_accent)
    x = hb_ratio * t1 / t2

    # set value to -1 or 1 if smaller or larger.
    x = np.clip(x, -1, 1)
    t = np.arccos(x)
    # t = np.nan_to_num(t, nan=0)  # TODO this should be removed. Check how to solve this.
    oh = 1 / np.pi * (t - np.sin(t) * np.cos(t)) * (1 / np.cos(theta_s_accent) + 1 / np.cos(theta_v_accent))

    return cos_eta_accent, a_v, a_s, oh


def model(angles, kernel, parameters=None, hotspot_width=None):
    """
    Calculate the kernel values for different models.

    Parameters
    ----------
    angles : dict
        Dictionary containing the solar and view zenith and azimuth angles. The keys in the dictionary are:
        "View Zenith Angle", "Solar Zenith Angle", "Solar Azimuth Angle", "View Azimuth Angle".
    kernel : str
        The type of kernel to be calculated. The available options are:
        "vin_base", "vin_hot", "rl", "lsf", "chen", "rossthick", "rossthin", "lisparser", "lidenser", "GO_base", "GO_hot", "GO_complex".
    parameters : dict, optional
        Dictionary containing the parameters for the lisparser and lidenser models. The keys in the dictionary are:
        'b/r' and "h/b"
    hotspot_width : float, optional
        The hotspot width value to be used in the calculation.
    geometric_coefficients : dict, optional
        Dictionary containing the calculated geometric coefficients. The keys in the dictionary are:
        "cos_eta_accent", "a_v", "a_s", "oh".

    Returns
    -------
    kernel : numpy array or list of sympy expressions
        An array of calculated kernel values. If the hotspot width is not provided, the function returns a list of
        sympy expressions instead.

    Raises
    ------
    ValueError
        If an invalid value is provided for the `kernel` parameter.
    """
    theta_v = angles[VIEW_ZENITH_ANGLE_STRING]
    theta_s = angles[SOLAR_ZENITH_ANGLE_STRING]
    delta_phi = angles[SOLAR_AZIMUTH_ANGLE_STRING] - angles[VIEW_AZIMUTH_ANGLE_STRING]

    if kernel == "vin_base":
        kernel = 1 - np.cos(theta_v)

    elif kernel == "vin_hot":
        kernel = np.sin(theta_v) * np.cos(theta_s) * np.sin(theta_s) * np.cos(theta_v - theta_s) * np.cos(
            delta_phi)

    elif kernel == "rl":
        f = np.sqrt((np.tan(theta_s) ** 2) + (np.tan(theta_v) ** 2) - 2 * np.tan(theta_s) * np.tan(
            theta_v) * np.cos(delta_phi))
        f_n = np.tan(theta_s)
        if hotspot_width is None:
            k = sy.symbols('k')
            kernel = list([])
            for observation in range(len(theta_v)):
                if lognormal is False:
                    kernel.append(
                        (sy.exp(-k * f[observation]) - sy.exp(-k * f_n[observation])) /
                        (1 - sy.exp(-k * f_n[observation])))
                else:
                    kernel.append(
                        (sy.exp(-sy.exp(k) * f[observation]) - sy.exp(-sy.exp(k) * f_n[observation])) /
                        (1 - sy.exp(-sy.exp(k) * f_n[observation])))

        else:
            k = hotspot_width
            if lognormal is False:
                kernel = (np.exp(-k * f) - np.exp(-k * f_n)) / (1 - np.exp(-k * f_n))
            else:
                kernel = (np.exp(-np.exp(k) * f) - np.exp(-np.exp(k) * f_n)) / (1 - np.exp(-np.exp(k) * f_n))

    elif kernel == "lsf":
        kernel = (1 + 2 * np.cos(theta_v)) / (np.sqrt(0.96) + 1.92 * np.cos(theta_v)) - 1 / 4 * np.cos(
            theta_v) / (1 + 2 * np.cos(theta_v)) + 0.15 * (1 - np.exp(-0.75 / np.cos(theta_v))) - 1.0304
        # Normalized such that it's comparable with vinnikov model parameter
    elif kernel == "lsf_adapted":
        kernel = ((1 + 2 * np.cos(theta_v)) / (np.sqrt(0.96) + 1.92 * np.cos(theta_v)) - 1 / 4 * np.cos(
            theta_v) / (1 + 2 * np.cos(theta_v)) + 0.15 * (1 - np.exp(-0.75 / np.cos(theta_v))) - 1.0304) / 0.140220726

    elif kernel == "chen":
        eta = np.arccos(np.cos(theta_s) * np.cos(theta_v) + np.sin(theta_s) * np.sin(theta_v) * np.cos(delta_phi))
        # if parameters["hotspot_width"] is None:
        if hotspot_width is None:
            b = sy.symbols('B')
            kernel = list([])
            for observation in range(len(theta_v)):
                if lognormal:
                    kernel.append(sy.exp(-eta[observation] / (np.pi * sy.exp(b))))
                else:
                    kernel.append(sy.exp(-eta[observation] / (np.pi * b)))
        else:
            # k = parameters["hotspot_width"]
            b = hotspot_width
            if lognormal:
                kernel = np.exp(-eta / (np.pi * np.exp(b)))
            else:
                kernel = np.exp(-eta / (np.pi * b))

    elif kernel == "chen_relative_correction":
        eta = np.arccos(np.cos(theta_s) * np.cos(theta_v) + np.sin(theta_s) * np.sin(theta_v) * np.cos(delta_phi))
        # if parameters["hotspot_width"] is None:
        if hotspot_width is None:
            b = sy.symbols('B')
            kernel = list([])
            for observation in range(len(theta_v)):
                if lognormal:
                    kernel.append(sy.exp(-eta[observation] / (np.pi * sy.exp(b))) - sy.exp(
                        -np.arccos(np.cos(theta_s[observation])) / (np.pi * sy.exp(b))))
                else:
                    kernel.append(sy.exp(-eta[observation] / (np.pi * b)) - sy.exp(
                        -np.arccos(np.cos(theta_s[observation])) / (np.pi * b)))
        else:
            # k = parameters["hotspot_width"]
            b = hotspot_width
            if lognormal:
                kernel = np.exp(-eta / (np.pi * np.exp(b))) - np.exp(-np.arccos(np.cos(theta_s)) / (np.pi * np.exp(b)))

            else:
                kernel = np.exp(-eta / (np.pi * b)) - np.exp(-np.arccos(np.cos(theta_s)) / (np.pi * b))

    elif kernel == "rossthick":
        eta = np.arccos(np.cos(theta_s) * np.cos(theta_v) + np.sin(theta_s) * np.sin(theta_v) * np.cos(delta_phi))
        kernel = ((np.pi / 2 - eta) * np.cos(eta) + np.sin(eta)) / (np.cos(theta_s) + np.cos(theta_v)) - (
                np.pi / 4)

    elif kernel == "rossthin":
        eta = np.arccos(np.cos(theta_s) * np.cos(theta_v) + np.sin(theta_s) * np.sin(theta_v) * np.cos(delta_phi))
        kernel = ((np.pi / 2 - eta) * np.cos(eta) + np.sin(eta)) / (np.cos(theta_s) * np.cos(theta_v)) - (
                np.pi / 2)

    elif kernel == "lisparser":
        cos_eta_accent, a_v, a_s, oh = geometricParameters(theta_v, theta_s, delta_phi, parameters)
        kernel = oh - a_v - a_s + 0.5 * a_v * a_s * (1 + cos_eta_accent)

    elif kernel == "lidenser":
        cos_eta_accent, a_v, a_s, oh = geometricParameters(theta_v, theta_s, delta_phi, parameters)
        kernel = (1 + cos_eta_accent) * a_v * a_s / (a_v + a_s - oh) - 2

    elif kernel == "GO_base":
        cos_eta_accent, a_v, a_s, oh = geometricParameters(theta_v, theta_s, delta_phi, parameters)
        kernel = a_v

    elif kernel == "GO_hot":
        cos_eta_accent, a_v, a_s, oh = geometricParameters(theta_v, theta_s, delta_phi, parameters)
        kernel = a_v + a_s - oh

    elif kernel == "GO_complex":
        cos_eta_accent, a_v, a_s, oh = geometricParameters(theta_v, theta_s, delta_phi, parameters)
        kernel = a_v * cos_eta_accent

    else:
        kernel = 'Not Available'
    return kernel
