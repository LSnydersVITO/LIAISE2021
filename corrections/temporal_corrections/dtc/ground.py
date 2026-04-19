import math
from datetime import datetime, time as time_package

import numpy as np
import pandas as pd

from corrections.temporal_corrections.dtc.dtc import diurnal_cycle_function, diurnal_temperature_cycle
from corrections.temporal_corrections.temp_corr_variables import *
from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import BBT_INSTEAD_OF_LST, BBT_STRING, LST_STRING
from utils.coordinates import get_field_lat_lon
from utils.time import convert_ddmmyy_to_datetime, calculate_hours_of_daylight

temperature_string = BBT_STRING if BBT_INSTEAD_OF_LST else LST_STRING
emissivity = 1 if BBT_INSTEAD_OF_LST else EMISSIVITY


def get_temperature_cycles_from_ground_measurements(planes):
    """
        Retrieve temperature cycles from ground measurements.

        This function calculates temperature cycles from ground measurements for each day provided in the `planes`
        dictionary. It calls the `get_dtc_single_day_ground_observations` function to process the ground observations
         and obtain additional time values, temperature cycle values, and diurnal cycle parameters for each day.

        Parameters:
            planes (dict): Dictionary containing ground measurements for each day.
                           Format: {str(day): {'ground_observation1', 'ground_observation2', ...}}

        Returns:
            dict: A dictionary containing temperature cycles for each day.
                  Format: {str(day): {"timestamps": additional_t_values,
                                       "temperatures": temperature_cycle_values,
                                       "dtc parameters": dtc_parameters}}
    """
    temperature_cycles = {}

    for day in planes:
        additional_t_values, temperature_cycle_values, dtc_parameters, times_ground, lst_ground = \
            get_dtc_single_day_ground_observations(day)
        temperature_cycles[day] = {"timestamps": additional_t_values,
                                   "temperatures": temperature_cycle_values,
                                   "dtc parameters": dtc_parameters,
                                   "original observation times": times_ground,
                                   "original observed temperatures": lst_ground
                                   }
    return temperature_cycles


def get_dtc_single_day_ground_observations(day):
    """
    This function takes a date and returns a diurnal temperature cycle for that day, based on LST data.

    Args:
        day (str): A string representing the date in the format 'DDMMYY' or 'YYYY-MM-DD'.

    Returns:
        temperature_cycle_values (list): A list of y-values representing the fitted temperature values for the diurnal
         cycle.

        additional_t_values (ndarray): An array of x-values representing the time of day.

        lst (list): A list of LST temperature values.

        t_list (list): A list of corresponding times in decimal hours.

        parameters (tuple): A tuple containing the optimized parameters for the diurnal cycle function,
         in the order (t_m, T_0, T_a, w).
        """
    latitude, _ = get_field_lat_lon()
    day_of_the_year = convert_ddmmyy_to_datetime(day)
    w = calculate_hours_of_daylight(day_of_the_year=day_of_the_year, latitude=latitude)

    t, lst = extract_time_and_lst_from_ground_data(day)

    # # Remove any NaN values from lst and corresponding values from t_list # TODO remove code in case the line below
    #  functions. i = 0 while i < len(lst): if math.isnan(lst[i]): lst.pop(i) t.pop(i) else: i += 1

    # Remove NaN values from the lists
    lst, t = zip(*[(lst_val, time_point) for lst_val, time_point in zip(lst, t) if not math.isnan(lst_val)])

    # Fit the diurnal cycle function to the selected LST data points
    popt = diurnal_temperature_cycle(t, lst, maximum_likelihood=MAXIMUM_LIKELIHOOD_DTC, half_width_cycle=w)
    t_m, T_0, T_a, w = popt

    # Generate additional time values to plot the fitted curve
    additional_t_values = np.linspace(DTC_START_TIME_DECIMAL, DTC_STOP_TIME_DECIMAL, 1000)
    # Generate y-values for the fitted curve using the diurnal_cycle_function and the optimized parameters
    temperature_cycle_values = diurnal_cycle_function(additional_t_values, t_m, T_0, T_a, w)

    return additional_t_values, temperature_cycle_values, (t_m, T_0, T_a, w), t, lst


def extract_time_and_lst_from_ground_data(day):
    """
    Extract time and Land Surface Temperature (LST) data points for a given day.

    This function takes a day in the 'DDMMYY' format and extracts the corresponding time and LST data points
    from an initialized pandas DataFrame containing ground data.

    Parameters:
        day (str): The day in the 'DDMMYY' format for which to extract data.

    Returns:
        tuple: A tuple containing two lists.
        1. t_decimal (list[float]): A list of time points in decimal hours format (e.g., 6.5 for 06:30).
        2. lst (list[float]): A list of LST values corresponding to the extracted time points.

    Note:
        - The function assumes that the pandas DataFrame `dataframe` has been initialized
          and contains ground data, including the 'LST' column and a valid time index.
        - The day format should go from 'DDMMYY' to 'YYYY-MM-DD' before extracting the data.
        - The LST data points are selected within a specified time range defined by DTC_START_TIME and DTC_STOP_TIME.
        - Ensure that the DataFrame index is in datetime format and sorted before using this function.

    Example:
        # Extract time and LST data for a specific day (e.g., 30th July 2023)
        day_data = '300723'
        time_points_decimal, lst_values = extract_time_and_lst_from_ground_data(day_data)
    """

    # day format should go from 'DDMMYY' to 'YYYY-MM-DD'
    if len(day) == 6:
        day = '20' + day[-2:] + '-' + day[2:4] + '-' + day[:2]

    # Load data from excel file
    dataframe = init_alfalfa_ground_data()

    # Define start and end times for selecting LST data points
    start_point = day + DTC_START_TIME
    end_point = day + DTC_STOP_TIME

    # Select LST data points within the specified time range
    dataframe_selected = dataframe.loc[start_point:end_point]

    # Extract times from the selected LST data points
    t = [time.strftime('%H:%M') for time in dataframe_selected.index.time]
    # Extract LST values from the selected data points
    lst = list(dataframe_selected[temperature_string].values)

    t_decimal = []

    # Convert times to decimal hours and add them to t_decimal
    for timestamp in t:
        dt = datetime.combine(datetime.min, time_package.fromisoformat(timestamp))
        seconds = (dt - dt.replace(hour=0, minute=0, second=0, microsecond=0)).total_seconds()
        t_decimal.append(seconds / 3600)

    return t_decimal, lst


def init_alfalfa_ground_data():
    """
    This function reads in a provided Excel file "LIAISE_observationsOverview.xlsx" and returns a pandas dataframe
    with the contents of the file. The 'Datetime' column of the dataframe is converted to a datetime type and set as
    the index. LST (Land Surface Temperature) is calculated based on the 'L_out' column in the dataframe.

    Returns: pandas.DataFrame: A dataframe with the contents of the "LIAISE_observationsOverview.xlsx" file and the
    'Datetime' column as the index.
    """

    # Read the Excel file, excluding the second row that shows the units
    df = pd.read_excel(PATH_ALFALFA_GROUND_OBSERVATIONS, header=[0], skiprows=[1])

    # convert to datetime object
    df['Date'] = pd.to_datetime(df['YYYY'] * 1000 + df['DOY'], format='%Y%j')

    # Convert HHMM to HH:MM
    df['HHMM'] = df['HHMM'].apply(lambda x: '{0:0>4}'.format(x))  # add leading zero
    df['Time'] = pd.to_datetime(df['HHMM'], format='%H%M').dt.time

    # Calculate LST
    df[temperature_string] = (df["L_out"] / (emissivity * STEFAN_BOLTZMANN)) ** (1 / 4)

    # Combine 'Date' and 'Time' columns into a single datetime column
    df['DateTime'] = df['Date'] + pd.to_timedelta(df['Time'].astype(str))

    # Set 'DateTime' column as the index and drop unnecessary columns
    df.set_index('DateTime', inplace=True)
    df.drop(['Date', 'Time', 'YYYY', 'DOY', 'HHMM', 'SS'], axis=1, inplace=True)

    return df
