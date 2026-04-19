from corrections.directional_corrections.parametric_model import model as pm
from corrections.directional_corrections.parametric_model import kernel_main
from data_retrieval.fields.fields_functions import get_mean_field_temperatures_and_angles
from utils.arrays import remove_zeros_from_lists
from data_retrieval.fields.fields_functions import convert_mean_field_angles_list_to_dictionary
from corrections.directional_corrections.dir_variables import *
from utils.other import *
from utils.coordinates import *
from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import *
from corrections.directional_corrections.parametric_model.trd_fitting import trd_optimization
from images.figure_variables import *

temperature_string = BBT_STRING if BBT_INSTEAD_OF_LST else LST_STRING


def directionally_correct_field(field, coefficients):
    """
        Apply directional temperature correction to a field of flight observations.

        Args:
            field (dict): Nested dictionary containing flight observations organized by day and plane.
                          Keys: Day strings, Values: Nested dictionaries of plane names and observations.
                          Observation keys: VIEW_ZENITH_ANGLE_STRING, SOLAR_ZENITH_ANGLE_STRING,
                                            VIEW_AZIMUTH_ANGLE_STRING, SOLAR_AZIMUTH_ANGLE_STRING, LST_STRING
            coefficients (dict): Coefficients used for temperature estimation.

        Returns:
            dict: Corrected field of flight observations with directional temperature correction.

        Notes:
            This function applies directional temperature correction to a field of flight observations across different
            days and planes. The correction is based on the estimated temperature difference between nadir angles and
            the provided observation angles for each pixel.

        Example:
            field = {
                "2023-08-07": {
                    "Plane_A": {
                        1: {
                            VIEW_ZENITH_ANGLE_STRING: 30.0,
                            SOLAR_ZENITH_ANGLE_STRING: 45.0,
                            VIEW_AZIMUTH_ANGLE_STRING: 120.0,
                            SOLAR_AZIMUTH_ANGLE_STRING: 180.0,
                            LST_STRING: 15.0
                        },
                        # ...
                    },
                    "Plane_B": {
                        # ...
                    }
                },
                "2023-08-08": {
                    # ...
                }
            }
            coefficients = {...}  # Coefficients for temperature estimation
            corrected_field = directionally_correct_field(field, coefficients)

        """
    corrected_field = {}
    for day, field_day in field.items():
        corrected_field[day] = {}
        for plane, field_plane in field_day.items():
            # Apply directional correction to observations for the current plane and day
            corrected_field[day][plane] = directionally_correct_field_single_plane(field_plane, coefficients)

    return corrected_field


def directionally_correct_field_single_plane(field_flights, coefficients):
    """
    Apply directional correction to a field of flight observations using estimated temperature differences.

    Args:
        field_flights (dict): Dictionary containing flight observations for different locations and observation numbers.
                             Keys: Location names, Values: Nested dictionaries of observation numbers and observations.
                             Observation keys: VIEW_ZENITH_ANGLE_STRING, SOLAR_ZENITH_ANGLE_STRING,
                                               VIEW_AZIMUTH_ANGLE_STRING, SOLAR_AZIMUTH_ANGLE_STRING, LST_STRING
        coefficients (dict): Coefficients used for temperature estimation.

    Returns:
        dict: Corrected flight observations with directional temperature correction.
    """
    # TODO: check if you can calculate one nadir temperature
    corrected_field_flights = {}
    for location, observations in field_flights.items():
        corrected_field_flights[location] = {}
        for observation_nr, observation in observations.items():
            corrected_field_flights[location][observation_nr] = observation
            corrected_field_flights[location][observation_nr][
                temperature_string] = directionally_correct_pixel_to_nadir(
                observation, coefficients, pm_nadir_temperature=None)

    return corrected_field_flights


def directionally_correct_pixel_to_nadir(pixel_observation, coefficients, pm_nadir_temperature=None):
    """
    Corrects a pixel observation based on estimated temperature differences between nadir and observation angles.

    Args:
        pixel_observation (dict): Dictionary containing observation parameters, including view and solar angles.
                                  Keys: VIEW_ZENITH_ANGLE_STRING, SOLAR_ZENITH_ANGLE_STRING,
                                        VIEW_AZIMUTH_ANGLE_STRING, SOLAR_AZIMUTH_ANGLE_STRING, LST_STRING
        coefficients (dict): Coefficients used for temperature estimation.
        pm_nadir_temperature (float, optional): Temperature at nadir angles. If not provided, it will be estimated
                                                using the provided coefficients and observation angles.

    Returns:
        float: Corrected pixel observation based on estimated temperature differences.

    Notes:
        This function calculates a temperature correction for a given pixel observation by considering the estimated
        temperature difference between nadir angles (view zenith and azimuth = 0) and the provided observation angles.
        If pm_nadir_temperature is not given, it estimates the nadir temperature using the provided coefficients and
        the observation's solar angles.

    Example:
        pixel_observation = {
            VIEW_ZENITH_ANGLE_STRING: 30.0,
            SOLAR_ZENITH_ANGLE_STRING: 45.0,
            VIEW_AZIMUTH_ANGLE_STRING: 120.0,
            SOLAR_AZIMUTH_ANGLE_STRING: 180.0,
            LST_STRING: 15.0
        }
        coefficients = {...}  # Coefficients for temperature estimation
        corrected_value = directionally_correct_pixel_to_nadir(pixel_observation, coefficients)

    """
    # TODO: is it justified to correct the pixel by assuming view angles are zero
    #  and solar angles are the same as the observation?
    if pm_nadir_temperature is None:
        # If nadir temperature is not provided, estimate it using solar angles from pixel observation
        pm_nadir_coordinates = {VIEW_ZENITH_ANGLE_STRING: 0,
                                SOLAR_ZENITH_ANGLE_STRING: pixel_observation[SOLAR_ZENITH_ANGLE_STRING],
                                VIEW_AZIMUTH_ANGLE_STRING: 0,
                                SOLAR_AZIMUTH_ANGLE_STRING: pixel_observation[SOLAR_AZIMUTH_ANGLE_STRING]}

        pm_nadir_temperature, _ = estimate_temperature(KERNELS, coefficients,
                                                       coordinates=pm_nadir_coordinates)
        # TODO: are the coordinates okay or should it be corrected (e.g. -180)

    # Prepare pixel coordinates for temperature estimation
    pixel_coordinates = {VIEW_ZENITH_ANGLE_STRING: pixel_observation[VIEW_ZENITH_ANGLE_STRING],
                         SOLAR_ZENITH_ANGLE_STRING: pixel_observation[SOLAR_ZENITH_ANGLE_STRING],
                         VIEW_AZIMUTH_ANGLE_STRING: pixel_observation[VIEW_AZIMUTH_ANGLE_STRING],
                         SOLAR_AZIMUTH_ANGLE_STRING: pixel_observation[SOLAR_AZIMUTH_ANGLE_STRING]}

    # Estimate temperature at the given pixel coordinates
    pm_estimated_temperature, _ = estimate_temperature(KERNELS, coefficients, coordinates=pixel_coordinates)

    # Calculate the temperature correction by comparing estimated temperatures at nadir and pixel angles
    correction = pm_estimated_temperature - pm_nadir_temperature

    # Apply the temperature correction to the original pixel observation
    corrected_pixel = pixel_observation[temperature_string] - correction

    return corrected_pixel


def estimate_individual_trd_coefficients_field_for_multiple_days(field_multiple_days,median_temperature_instead_of_mean=True):
    trd_coefficients_multiple_days = {}
    for day, field in field_multiple_days.items():
        trd_coefficients_one_day=estimate_trd_coefficients_field({day:field},
                                                 median_temperature_instead_of_mean=median_temperature_instead_of_mean)

        trd_coefficients_multiple_days[day] = trd_coefficients_one_day

    return trd_coefficients_multiple_days


def estimate_trd_coefficients_field(field, median_temperature_instead_of_mean=True):
    """
    Estimate coefficients for Thermal Radiation Directionality (TRD) in a given field.

    Parameters:
        field (dict): Crop field LST observations {position: {observation: {LST_STRING: LST_value, ...}, ...}, ...}

        median_temperature_instead_of_mean (bool): if True the median field temperatures are used instead of the mean
        field temperatures. If False, the mean field temperatures are used. Default is True

    Returns:
        dict: Coefficients representing Thermal Radiation Directionality (TRD) in the field.
              These coefficients are estimated based on the mean field angles and mean field temperatures.


    Example:
        # Define inputs
        crop_field_data = {
            'Position1': {
                'Observation1': {'LST': 25.0, 'View zenith angle': 30.0, 'Solar zenith angle': 20.0, ...},
                'Observation2': {'LST': 26.5, 'View zenith angle': 40.0, 'Solar zenith angle': 50.0, ...},
                ...
            },
            'Position2': {
                ...
            },
            ...
        }

        # Estimate TRD coefficients for Thermal Radiation Directionality in the field
        trd_coefficients = estimate_trd_coefficients_field(crop_field_data)
    """
    # get mean angles and temperatures
    temperatures_all_days, angles_all_days = \
        get_mean_field_temperatures_and_angles(field,
                                               median_temperature_instead_of_mean=median_temperature_instead_of_mean)

    # estimate coefficients of mean angles and temperatures
    trd_coeff = estimate_coefficients(angles_all_days, temperatures_all_days)

    return trd_coeff


def estimate_coefficients(angles_init, temperatures_init, geo_param=None, relative_temperature=False):
    """
    Estimate the isotropic, baseshape, and hotspot coefficients based on observed temperatures and sun-sensor
    geometries.

    Parameters:
    angles (list or array): A list or array with elements [vza#, sza#, vaa#, saa#], where # represents an observation in
     degrees.
    observed_temperatures (list): A list with the temperatures for each observation.
    kernel_names (list): A list of kernel names, for example ["kernel1", "kernel2"...]

    Returns:
    tuple: A tuple containing:
        coef_dict (dict): A dictionary with coefficient names as keys and corresponding values as values.
        result (scipy.optimize.OptimizeResult): The optimization result from the scipy.optimize.least_squares function.
    """

    kernel_dict = {}
    coef_dict = {}

    # Remove zeros in observed_temperatures and corresponding angles
    observed_temperatures, angles, missing_observations = remove_zeros_from_lists(temperatures_init, angles_init)

    for i in missing_observations:
        print(f"Observation {str(i + 1)} is missing.")

    angles_dict = convert_mean_field_angles_list_to_dictionary(angles)

    # Get kernel values
    for kernel_name in KERNELS:
        kernel = pm.model(angles_dict, kernel_name, parameters=geo_param)
        kernel_dict[kernel_name] = kernel

    # Get initial coefficient values
    variables_str, initial_values, bounds = pm.set_init_coefficients(observed_temperatures, KERNELS,
                                                                     relative_temperature=relative_temperature,
                                                                     geometric_parameters=geo_param)
    # if 'b/r' in variables_str:
    #    geo_param_fixed = False

    # fit kernel values to equation to obtain coefficient values
    result = trd_optimization(initial_values, bounds, angles, observed_temperatures, variables_str,
                              angles_dict, kernel_dict, geo_param_fixed=True, geo_param=None)

    coefficients = list(result.get('x'))
    for number in range(len(variables_str)):
        coef_dict[variables_str[number]] = coefficients[number]

    # Jacobian -> Biased covariance matrix -> unbiased covariance matrix -> coefficients standard error
    cov_mat_bias = covariance_matrix_from_jacobian(result.get('jac'))
    if cov_mat_bias is not None:
        # TODO fix this. This has to do with the code for optimizing the parameters of the TRD by using Max. likelihood
        cov_mat = unbiased_covariance_matrix(cov_mat_bias, result["fun"])
        coef_std_err_dict = coefficients_standard_error_from_covariance_matrix(cov_mat, coef_dict.keys())
    else:
        cov_mat = None
        coef_std_err_dict = None

    return coef_dict, result, coef_std_err_dict, cov_mat


def estimate_temperatures(coefficients, coordinates=False, geo_param=None):
    """
    Calculate the temperatures of the TRD based on the provided kernels and their coefficients.

    Parameters:
        coefficients (dict): Dictionary of coefficient names and their values.
        coordinates (numpy.ndarray, optional): Array with sun-sensor geometries.
            It should have the shape (n, 4) where n is the number of observations. Each row should
            contain four angles: [view zenith angle (VZA), solar zenith angle (SZA),
            view azimuth angle (VAA), solar azimuth angle (SAA)] in radians.
            If not specified, every (whole) angle is calculated using `get_angles_for_temperature_estimation`.

        geo_param (dict, optional): Dictionary of parameters for the geometric models. Defaults to None.

    Returns:
        tuple: A tuple containing two numpy.ndarray:
            - Array of temperatures calculated based on the provided kernels for each observation.
            - Dictionary of kernel temperatures for each observation.

    Notes:
        - The function uses the `estimate_temperature` function internally, which estimates the temperatures
          for given sun-sensor geometries using specified kernels and coefficients.
        - If `coordinates` is not provided, `get_angles_for_temperature_estimation` is used to generate
          the angles for temperature estimation.
        - The provided `coordinates` should be in radians for accurate calculations.
        - The function returns an array of temperatures for each observation in the same order as the input
          `coordinates`.
    """
    all_angles = False
    if coordinates is False:
        coordinates = generate_angles_for_temperature_estimation()
        all_angles = True

    coordinates_dict = {
        VIEW_ZENITH_ANGLE_STRING: [coords[0] for coords in coordinates],
        # # TODO change view azimuth angle to relative azimuth angle
        SOLAR_ZENITH_ANGLE_STRING: [coords[1] for coords in coordinates],
        VIEW_AZIMUTH_ANGLE_STRING: [coords[2] for coords in coordinates],
        SOLAR_AZIMUTH_ANGLE_STRING: [coords[3] for coords in coordinates]
    }

    # region calculate temperatures
    kernel_temperatures = {kernel_name: [] for kernel_name in KERNELS}
    temperatures = []

    for observation in range(len(coordinates_dict[VIEW_ZENITH_ANGLE_STRING])):
        observation_coordinates = {VIEW_ZENITH_ANGLE_STRING: coordinates[observation][0],
                                   SOLAR_ZENITH_ANGLE_STRING: coordinates[observation][1],
                                   VIEW_AZIMUTH_ANGLE_STRING: coordinates[observation][2],
                                   SOLAR_AZIMUTH_ANGLE_STRING: coordinates[observation][3]}

        temperature, kernel_temperature = estimate_temperature(KERNELS, coefficients, observation_coordinates,
                                                               geo_param=geo_param)

        temperatures.append(temperature)

        for kernel_name in kernel_temperature:
            kernel_temperatures[kernel_name] = np.append(kernel_temperatures[kernel_name],
                                                         kernel_temperature[kernel_name])

    if all_angles:
        for kernel_name in kernel_temperatures:
            kernel_temperatures[kernel_name] = np.reshape(kernel_temperatures[kernel_name],
                                                          (MAX_VIEW_ZENITH_ANGLE_FIGURE + 1, 361))
        temperatures = np.reshape(temperatures, (MAX_VIEW_ZENITH_ANGLE_FIGURE + 1, 361))

    return temperatures, kernel_temperatures


def estimate_temperature(kernel_names, coefficients, coordinates, geo_param=None):
    """
    Calculate an estimated temperature based on a set of kernel names, coefficients, and coordinates.

    Args:
        kernel_names (list): A list of kernel names to use for estimation.
        coefficients (dict): A dictionary of coefficients to use for estimation.
        coordinates (dict or list): A dictionary or list of view and solar angles to use for estimation.
        COORDINATES SHOULD BE IN DEGREES.
         If it is a list ([vza, sza, vaa, saa]), it gets converted.
        geo_param (dict, optional): A dictionary of geometric parameters to use for estimation.

    Returns:
        tuple: A tuple containing the estimated temperature and a dictionary of kernel temperatures.

    """
    # Convert list of coordinates to dictionary format if necessary
    if type(coordinates) == list:
        coordinates = {VIEW_ZENITH_ANGLE_STRING: convert_degrees_to_radians(coordinates[0]),
                       SOLAR_ZENITH_ANGLE_STRING: convert_degrees_to_radians(coordinates[1]),
                       VIEW_AZIMUTH_ANGLE_STRING: convert_degrees_to_radians(coordinates[2]),
                       SOLAR_AZIMUTH_ANGLE_STRING: convert_degrees_to_radians(coordinates[3])}

    else:
        coordinates = convert_angles_dictionary_to_radians(coordinates)

    # Initialize temperature variable with isotropic temperature if available, or zero if not
    temperature = coefficients.get('isotropic_temperature', 0)

    # Create dictionary of kernel objects for each kernel name
    kernels_dict = {kernel_name: kernel_main.estimate_kernel_value(kernel_name, coefficients, coordinates, geo_param)
                    for kernel_name in kernel_names}

    # Create dictionary of kernel temperatures for each kernel object
    kernel_temperatures = {kernel_name: [] for kernel_name in kernels_dict}

    # Iterate through each kernel object and coefficient value, calculate temperature, and store kernel temperature
    for kernel_name, kernel in kernels_dict.items():
        included = False
        for coefficient_name, coefficient_value in coefficients.items():
            if kernel_name in coefficient_name:
                temperature += coefficient_value * kernel
                kernel_temperatures[kernel_name].append(coefficient_value * kernel)
                included = True
        if not included:
            temperature += kernel
            kernel_temperatures[kernel_name].append(kernel)

    return temperature, kernel_temperatures


def generate_angles_for_temperature_estimation():
    """
    Generate angles for temperature estimation.

    This function calculates the necessary angles used for temperature estimation based on specific
    parameters. It generates arrays of view zenith angle (VZA), solar zenith angle (SZA),
    solar azimuth angle (SAA), and relative azimuth angle (rel_azimuth_angle) in radians for each
    combination of VZA and relative azimuth angle.

    Returns:
        numpy.ndarray: An array containing tuples of (VZA, SZA, rel_azimuth_angle, SAA) in radians
                       for each combination of VZA and relative azimuth angle.

    Note:
        - The constants MAX_VIEW_ZENITH_ANGLE_FIGURE, SOLAR_ZENITH_ANGLE_FIGURE, and
          SOLAR_AZIMUTH_ANGLE_FIGURE should be defined appropriately before calling this function.
        - The returned angles are in radians for further calculations.
        - The returned array will have a shape of (n_vza * n_rel_azimuth, 4), where n_vza is the
          number of elements in VZA array and n_rel_azimuth is the number of elements in the
          relative azimuth angle array.
    """
    vza = np.linspace(0, MAX_VIEW_ZENITH_ANGLE_FIGURE, MAX_VIEW_ZENITH_ANGLE_FIGURE + 1)
    sza = SOLAR_ZENITH_ANGLE_FIGURE
    saa = SOLAR_AZIMUTH_ANGLE_FIGURE
    rel_azimuth_angle = np.linspace(0, 360, 361)
    coordinates = np.array([(x, sza, y, saa) for x in vza for y in rel_azimuth_angle])

    return coordinates
