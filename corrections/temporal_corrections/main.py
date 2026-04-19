import numpy as np
import copy

import utils.other
from corrections.temporal_corrections.dtc import ground, airborne, dtc
from corrections.temporal_corrections.temp_corr_variables import *
from utils import time
from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import *


def temporal_correct_multiple_days(flights_dictionary, metadata_flights_dictionary):
    """
    This function takes in a dictionary of crop field observations for multiple flights, as well as corresponding
    metadata for each flight and a set of parametric_model. It applies a temporal correction to each observation,
    then calculates the mean field values for each observation across all flights. It then estimates coefficients
    for a function that relates observed values to angles, and prints out the max absolute bias, R-squared,
    and RMSE for the fit.

    :param flights_dictionary: A dictionary mapping flight names to crop field observations
    :param metadata_flights_dictionary: A dictionary mapping flight names to metadata for each flight
    :return: None
    """
    # Initialize reference temperature in case it is preset. Else assign None.
    initial_reference_temperature = set_reference_temperature()

    # Create empty dictionary for the temporal corrected flights
    crop_field_original, crop_field_corrected = {}, {}
    planes = utils.other.generate_plane_dictionary_from_flight_dictionary(flights_dictionary)

    # Determine DTC parameters
    if TEMPORAL_CORRECTION_FROM_ALFALFA_GROUND_MEASUREMENTS:  # Calculate DTC parameters based on ground measurements
        temp_cycles = ground.get_temperature_cycles_from_ground_measurements(planes)
    else:  # Calculate DTC parameters based on airborne measurements
        temp_cycles = airborne.get_temperature_cycles_from_airborne_measurements(planes, flights_dictionary,
                                                                                 metadata_flights_dictionary)

    # Correct each flight for each day
    for day in flights_dictionary:
        crop_field_original[day], crop_field_corrected[day], initial_reference_temperature = \
            temporal_correct_single_day(flights_dictionary[day],
                                        metadata_flights_dictionary[day],
                                        initial_reference_temperature,
                                        temp_cycles[day])

    return crop_field_corrected, crop_field_original, initial_reference_temperature, temp_cycles


def temporal_correct_single_day(day_flights_dictionary, day_metadata_flights_dictionary,
                                initial_reference_temperature,
                                temperature_cycle_day):
    """
    Apply temporal correction to crop field Land Surface Temperature (LST) observations for a single day.

    This function applies temporal correction to crop field Land Surface Temperature (LST) observations
    for each flight on a single day. The correction involves retrieving temporal correction values based
    on ground temperatures and relative ground temperatures. The LST observations are then corrected
    using these values and returned as two dictionaries: 'crop_field_original_day' with the original
    observations and 'crop_field_corrected_day' with the corrected observations. The initial_reference_temperature
    parameter is optional, and if not provided, it will be set based on the reference temperature from
    the first flight. The corrected LST values are scaled based on the change in the reference temperature
    to ensure consistency across all observations.

    Parameters:
        day_flights_dictionary (dict): A dictionary containing flights data for the day.
        day_metadata_flights_dictionary (dict): A dictionary containing metadata for each flight on the day.
        initial_reference_temperature (float): The initial reference temperature used for normalization.
        temperature_cycle_day (dict): A dictionary with temperature cycles for the day.

    Returns:
        tuple: A tuple of dictionaries containing corrected observed LST values and angles for each flight.
               The tuple contains the following elements:
               1. crop_field_original_day (dict): A dictionary with original LST observations for each flight.
               2. crop_field_corrected_day (dict): A dictionary with corrected LST observations for each flight.
               3. initial_reference_temperature (float): The reference temperature used for normalization.

    Note:
        - The 'day_flights_dictionary' contains flight data for different flights (orbit, cross PP, am/pm, etc.).
        - The 'day_metadata_flights_dictionary' contains metadata for each flight, which is used to retrieve
          temporal correction values.
        - The 'temperature_cycle_day' is a dictionary containing temperature cycles required for correction.

    Example:
        # Define inputs
        flights_data = {...}  # Flight data for the day (dictionary)
        metadata_data = {...}  # Metadata for each flight (dictionary)
        initial_ref_temp = 30.0  # Initial reference temperature (float)
        temp_cycles = {...}  # Temperature cycles for the day (dictionary)

        # Apply temporal correction
        crop_field_original, crop_field_corrected, final_ref_temp = temporal_correct_single_day(flights_data,
                                                                                                metadata_data,
                                                                                                initial_ref_temp,
                                                                                                temp_cycles)

    """
    crop_field_original_day, crop_field_corrected_day = {}, {}

    # iterate over the different flights (orbit, (cross PP), am/pm...)
    for flight in day_flights_dictionary:
        # Retrieve temporal correction values for the observations in a plane (7 observations max.)
        ground_temperatures, relative_temperatures, reference_temperature_flight = \
            retrieve_temporal_correction_values(day_metadata_flights_dictionary[flight],
                                                temperature_cycle_day["dtc parameters"],
                                                preset_reference_temperature=initial_reference_temperature)

        # Normalize relative temperatures based on initial reference temperature
        relative_temperatures_updated, initial_reference_temperature = \
            adjust_relative_temperatures(initial_reference_temperature,
                                         reference_temperature_flight,
                                         relative_temperatures)

        # Get original and corrected crop field.
        crop_field_original_day[flight] = day_flights_dictionary[flight]
        crop_field_corrected_day[flight] = apply_temporal_correction_single_flight(day_flights_dictionary[flight],
                                                                                   relative_temperatures_updated)

    return crop_field_original_day, crop_field_corrected_day, initial_reference_temperature


def set_reference_temperature():
    """
    Set the reference temperature based on preset or calculated values.

    This function sets the reference temperature based on the following priority:
    1. If PRESET_REFERENCE_TEMPERATURE is provided, it will be used as the reference temperature.
    2. If reference_day is provided, the maximum temperature from the temperature cycle of that day will be used.
    3. If neither PRESET_REFERENCE_TEMPERATURE nor reference_day is provided, the reference temperature will be None.

    Returns:
        float or None: The initial reference temperature to be used for temperature correction.
    """
    if PRESET_REFERENCE_TEMPERATURE:
        reference_temperature = PRESET_REFERENCE_TEMPERATURE

    elif REFERENCE_DAY:
        temperature_cycle, _ = ground.get_dtc_single_day_ground_observations(REFERENCE_DAY)
        reference_temperature = max(temperature_cycle) if temperature_cycle else None

    else:
        reference_temperature = None

    return reference_temperature


def adjust_relative_temperatures(initial_reference_temperature, reference_temperature_flight, relative_temperatures):
    """
    Adjust relative temperatures based on a reference temperature.

    This function takes a reference temperature and a dictionary of relative temperatures
    and adjusts the relative temperatures according to the reference temperature. If an
    initial reference temperature is provided, it will be used; otherwise, the
    reference_temperature_flight will be used as the initial reference temperature.

    Parameters:
        reference_temperature_flight (float): The reference temperature for adjustment.
        relative_temperatures (dict): A dictionary containing relative temperatures to be adjusted.
                                     The keys are observation identifiers, and the values are floats.
        initial_reference_temperature (float, optional): The initial reference temperature used for
                                                         normalization. If not provided, the
                                                         reference_temperature_flight will be used.

    Returns:
        tuple: A tuple containing two elements:
            1. dict: A dictionary with adjusted relative temperatures. The keys are observation identifiers,
                     and the values are the adjusted relative temperatures.
            2. float: The final reference temperature used for normalization.

    Example:
        # Define inputs
        initial_ref_temp = 30.0  # Initial reference temperature (float)
        ref_temp_flight = 28.5  # Reference temperature for adjustment (float)
        rel_temperatures = {'obs1': 2.0, 'obs2': 3.5, 'obs3': 4.2}

        # Adjust relative temperatures based on the reference temperature
        adjusted_relative_temperatures, final_ref_temp = adjust_relative_temperatures(ref_temp_flight,
                                                                                        rel_temperatures,
                                                                                        initial_ref_temp)
    """
    # Set the initial reference temperature if not yet done
    if initial_reference_temperature is None:
        initial_reference_temperature = reference_temperature_flight

    # Correct the relative temperatures for the initial reference temperature
    else:
        for observation in relative_temperatures:
            relative_temperatures[observation] *= (reference_temperature_flight / initial_reference_temperature)

    return relative_temperatures, initial_reference_temperature


def retrieve_temporal_correction_values(metadata_dictionary, dtc_parameters, preset_reference_temperature=None,
                                        crop_field_utc=True):
    """
    Calculate the temporal correction values for each observation based on the diurnal cycle of alfalfa ground LST
    observations.

    This function calculates the temporal correction values for each observation in the metadata dictionary based on
    the diurnal cycle. The diurnal cycle parameters (`dtc_parameters`) are used to estimate the temperature at the
    time of each observation. The temporal correction values are calculated as the ratio of the estimated
    temperatures to the reference temperature.

    Parameters:
        metadata_dictionary (dict): A dictionary with metadata for each observation.

        dtc_parameters (tuple): A tuple containing the diurnal cycle parameters (t_m, T_0, T_a, w).

        preset_reference_temperature (float, optional): A preset reference temperature to be used for normalizing the
        estimated temperatures. If not provided (default), the maximum temperature from the diurnal cycle functions
        corresponding to observation times is used.

        crop_field_utc (bool, optional): If True (default), the observation times are assumed to be in UTC. If False,
        a time zone correction is required for the observation times.

    Returns: tuple: A tuple containing two dictionaries and the reference temperature: - dtc_temperatures_dictionary
    (dict): A dictionary with the estimated temperatures for each observation. -
    relative_correction_temperatures_dictionary (dict): A dictionary with the estimated temperatures normalized by
    the reference temperature for each observation. - reference_temperature (float): The reference temperature used
    for normalization.

    Note:
        - The observation times in `metadata_dictionary` must be in the format "YYYY-MM-DD HH:MM:SS".
        - The `dtc_parameters` tuple must contain four elements: t_m (midpoint time), T_0 (minimum temperature),
          T_a (amplitude of the diurnal temperature cycle), and w (period of the diurnal cycle in hours).
        - If `preset_reference_temperature` is provided, it will be used as the reference temperature for normalization.
          Otherwise, the maximum temperature from the diurnal cycle corresponding to observation times will be used.
    """

    # Extract observation times from metadata
    if not crop_field_utc:  # TODO check this
        raise TypeError("need a correction")

    t_m, T_0, T_a, w = dtc_parameters
    observation_times_dictionary = time.convert_metadata_dictionary_to_datetime_dictionary(metadata_dictionary)

    # Calculate estimated DTC temperature for each observation
    time_in_hours = time.convert_observations_datetime_to_float(observation_times_dictionary)
    dtc_temperatures_for_observation_times = dtc.diurnal_cycle_function(time_in_hours, t_m, T_0, T_a, w)

    # The reference temperature depends on the number of flight planes. If there are multiple flight planes,
    # the maximum temperature of the diurnal cycle functions as reference temperature.
    if preset_reference_temperature:
        reference_temperature = preset_reference_temperature

    else:  # max DTC temperature corresponding to observation as reference
        reference_temperature = max(dtc_temperatures_for_observation_times)

    # Normalize estimated temperatures by the reference temperature
    relative_correction_temperatures = np.array(dtc_temperatures_for_observation_times) / reference_temperature

    # Initialize empty dictionaries for estimated and relative estimated temperatures
    dtc_temperatures_dictionary, relative_correction_temperatures_dictionary = {}, {}

    # Iterate over each observation in the metadata dictionary and assign the corresponding
    # estimated and relative estimated temperatures to their respective dictionaries
    for index, observation in enumerate(metadata_dictionary):
        dtc_temperatures_dictionary[observation] = dtc_temperatures_for_observation_times[index]
        relative_correction_temperatures_dictionary[observation] = relative_correction_temperatures[index]

    # Return the estimated temperatures and relative estimated temperatures as dictionaries
    return dtc_temperatures_dictionary, relative_correction_temperatures_dictionary, reference_temperature


def apply_temporal_correction_single_flight(crop_field_dict, temporal_correction_dict):
    """
    Apply temporal correction to crop field LST observations.

    Parameters: crop_field_dict (dict): Crop field LST observations {position: {observation: {LST_STRING: LST_value,
    ...}, ...}, ...} temporal_correction_dict (dict): Temporal correction values for each observation {observation:
    correction_value, ...}

    Returns: dict: New dictionary with corrected crop field LST observations {position: {observation: {LST_STRING:
    corrected_LST, ...}, ...}, ...}
    """
    crop_field_new = copy.deepcopy(crop_field_dict)
    temperature_string = BBT_STRING if BBT_INSTEAD_OF_LST else LST_STRING
    for position in crop_field_dict:
        for observation in crop_field_dict[position]:
            crop_field_new[position][observation][temperature_string] = crop_field_dict[position][observation][
                                                                            temperature_string] / \
                                                                        temporal_correction_dict[observation]
    return crop_field_new
