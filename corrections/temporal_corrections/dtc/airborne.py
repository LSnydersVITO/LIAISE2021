from datetime import datetime, timedelta

import numpy as np
import utils.arrays
import utils.time
from corrections.temporal_corrections.dtc.dtc import diurnal_cycle_function, diurnal_temperature_cycle
from corrections.temporal_corrections.temp_corr_variables import *
# Import modules from your project (local imports)
from data_retrieval.fields import fields_functions
from utils import folder_structure
from variables import FIELD_PATH
from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import *
from utils.coordinates import get_field_lat_lon
from utils.time import convert_ddmmyy_to_datetime, calculate_hours_of_daylight


def get_temperature_cycles_from_airborne_measurements(planes, flight_dictionary=False, metadata_dict=False):
    """
    Retrieve temperature cycles from airborne measurements.

    Parameters:
        planes (dict): Dictionary containing airborne measurements for each day.
                       {str(day): {'plane1', 'plane2', ...}}
        flight_dictionary (dict, optional): Dictionary containing flight data for each day. Default is False.
        metadata_dict (dict, optional): Dictionary containing metadata for the flights. Default is False.

    Returns:
        dict: A dictionary containing temperature cycles for each day.
              {str(day): {"timestamps": t_values, "temperatures": temperatures, "dtc parameters": dtc_parameters,
                          "original observation times": original_t_values,
                          "original observed temperatures": original_temperatures}}

    """
    temperature_cycles = {}

    # Initialize data
    times_and_temperatures = get_flight_times_and_temperatures(planes, flight_dictionary, metadata_dict)

    # Initial guess for diurnal cycle function parameters
    for day in planes:
        times_day = times_and_temperatures[day]['observation times']
        temperatures_day = times_and_temperatures[day]['observed temperatures']

        additional_t_values, temperature_cycle_values, dtc_parameters = \
            get_dtc_single_day_airborne_observations(times_day, temperatures_day, day)

        temperature_cycles[day] = {"timestamps": additional_t_values,
                                   "temperatures": temperature_cycle_values,
                                   "dtc parameters": dtc_parameters,
                                   "original observation times": times_day,
                                   "original observed temperatures": temperatures_day}

    return temperature_cycles


def get_dtc_single_day_airborne_observations(timestamps, temperatures, day):
    """
     Perform diurnal cycle fitting on airborne observations and return the results.

     Parameters:
         timestamps (array-like): Array containing timestamps for observations.
         temperatures (array-like): Array containing corresponding temperature observations.
         day (str): Sting with ddmmyy format.

     Returns:
         tuple: A tuple containing three arrays:
                - dtc_time_values: Additional time values for plotting purposes.
                - dtc_temperature_values: Fitted temperature values using the diurnal cycle.
                - dtc_parameters: Parameters resulting from the diurnal cycle fit.

     """
    latitude, _ = get_field_lat_lon()
    day_of_the_year = convert_ddmmyy_to_datetime(day)
    w = calculate_hours_of_daylight(day_of_the_year=day_of_the_year, latitude=latitude)

    # Remove nan values of temperatures and corresponding timestamps
    temperatures, timestamps = utils.arrays.remove_nans_from_lists(temperatures, timestamps)

    # Fit diurnal cycle
    dtc_parameters = diurnal_temperature_cycle(timestamps, temperatures, maximum_likelihood=MAXIMUM_LIKELIHOOD_DTC,
                                               half_width_cycle=w)

    # Extract diurnal cycle parameters
    t_m, T_0, T_a, w = dtc_parameters

    # Generate additional time values for plotting purposes
    dtc_time_values = np.linspace(DTC_START_TIME_DECIMAL, DTC_STOP_TIME_DECIMAL, 1000)

    # Generate y-values for the fitted curve using the diurnal_cycle_function and the optimized parameters
    dtc_temperature_values = diurnal_cycle_function(dtc_time_values, t_m, T_0, T_a, w)

    return dtc_time_values, dtc_temperature_values, dtc_parameters


def get_flight_times_and_temperatures(planes, flights_dict=False, metadata_dict=False):
    """
    Retrieve flight times and temperatures for specific field observations.

    Parameters:
        planes (dict): Dictionary of observation sets. {str(day): list(str(plane1), str(plane2), ...)}
        flights_dict (dict, optional): Dictionary containing flight data for each day. Default is False.
        metadata_dict (dict, optional): Dictionary containing metadata for the flights. Default is False.

    Returns:
        dict: Dictionary of observation times and temperatures for each day.
            {str(day): {'observation times': list, 'observed temperatures': list}}
    """

    # Get flight data and metadata using the provided planes dictionary
    if flights_dict is False:
        flights_dict, metadata_dict = folder_structure.get_field_data(field_path=FIELD_PATH, days_and_planes=planes)

    time_temperature_dictionary = {}

    # Iterate over each day
    for day in flights_dict:
        # Initialize lists for temperatures and times
        day_temperatures, day_times = [], []

        for plane in flights_dict[day]:
            # Get observation times and temperatures for a single plane
            plane_times, plane_temperatures = \
                assign_times_and_temperatures_for_single_plane(flights_dict, day, plane, metadata_dict)

            # Extend lists with plane-specific data
            day_times.extend(plane_times)
            day_temperatures.extend(plane_temperatures)

        # Populate the dictionary with observation times and temperatures for the day
        time_temperature_dictionary[day] = {'observation times': day_times, 'observed temperatures': day_temperatures}

    return time_temperature_dictionary


def assign_times_and_temperatures_for_single_plane(flights_dict, day, plane, metadata_dict):
    """
    Assign observation times and temperatures for a single plane's observation.

    This function calculates the observation times and temperatures for a specific plane's observation
    on a given day. It uses flight data, metadata, and known temperature information (if available).

    Parameters:
        flights_dict (dict): A dictionary containing flight data.
        day (str): The specific day for the observation.
        plane (str): The specific plane for the observation.
        metadata_dict (dict): A dictionary containing metadata information.

    Returns:
        tuple: A tuple containing two lists - observation times (in hours since midnight) and observed temperatures.
    """
    times = []
    temperatures = []

    temperature_string = BBT_STRING if BBT_INSTEAD_OF_LST else LST_STRING

    # Calculate mean field values and convert metadata to datetime dictionary
    data, angles, observed_temperatures = fields_functions.get_mean_field_values_single_plane(
        flights_dict[day][plane], median_temperature_instead_of_mean=MEDIAN_FIELD_TEMPERATURES_INSTEAD_OF_MEAN)
    metadata_plane = utils.time.convert_metadata_dictionary_to_datetime_dictionary(metadata_dict[day][plane])

    # Iterate over each temperature observation
    for observation in data[temperature_string]:
        # Extract time from the observation datetime string
        datetime_string = metadata_plane[observation]
        time_string = datetime_string[11:]
        time_obj = datetime.strptime(time_string, '%H:%M:%S').time()

        # Convert time to hours since midnight
        delta = timedelta(hours=time_obj.hour, minutes=time_obj.minute, seconds=time_obj.second)
        time_in_hours = delta.total_seconds() / 3600

        # Append temperature and time values to their respective lists
        temperatures.append(data[temperature_string][observation])
        times.append(time_in_hours)

    return times, temperatures
