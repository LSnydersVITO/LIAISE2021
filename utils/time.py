from datetime import datetime, timedelta
from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import *
import math


def filename_to_datetime(filename):
    """
    Convert a filename with timestamp information to a corresponding datetime object.

    Args:
        filename (str): The filename containing timestamp information.

    Returns:
        datetime: A datetime object representing the date and time extracted from the filename.

    Raises:
        ValueError: If the filename format is incorrect or cannot be parsed.

    Example:
        >>> file_name = 'TASI_2021_07_19_101202_g_atm.LST.dat'
        >>> datetime_obj = filename_to_datetime(file_name)
        >>> print(datetime_obj)
        2021-07-19 10:12:02

    Note:
        The function assumes the filename format follows the pattern 'TASI_YYYY_MM_DD_HHMMSS_g_atm.LST.dat'.

    """
    try:
        year = int(filename[YEAR_S: YEAR_E])
        month = int(filename[MONTH_S: MONTH_E])
        day = int(filename[DAY_S: DAY_E])
        hour = int(filename[HOUR_S: HOUR_E])
        minute = int(filename[MINUTE_S: MINUTE_E])
        second = int(filename[SECOND_S: SECOND_E])
        return datetime(year, month, day, hour, minute, second)
    except ValueError:
        # If there's any error converting the values, return None or raise an exception as needed.
        return None


def convert_metadata_dictionary_to_datetime_dictionary(metadata_dictionary, hours_and_minutes_format=False):
    """
    Converts a dictionary of metadata information for observations into a dictionary of observation datetimes.

    Parameters:

    metadata_dictionary : dict
        A dictionary of metadata information for observations. The keys are the observation names and the values are
        dictionaries containing information about the observations, including a description string containing the
         datetime information.

    metadata_in_utc : bool, optional
        Indicates whether the datetime information in the metadata is in UTC. Default is True.


    hours_and_minutes_format : bool, optional
        Indicates whether to include only hours and minutes in the output datetime strings. Default is False.

    Returns:
    --------
    dict
        A dictionary of observation datetimes. The keys are the observation names and the values are formatted datetime
        strings in the format "YYYY-MM-DD HH:MM:SS" (or "HH:MM" if hours_and_minutes_format is True).
    """

    # Create an empty dictionary to hold formatted datetime strings for each observation
    formatted_datetime_str_dictionary = {}

    # Loop over each observation in the metadata dictionary
    for observation in metadata_dictionary:
        description_string = metadata_dictionary[observation]["description"]
        # Extract datetime string from metadata string
        datetime_str = description_string.split("TASI_")[1][:17]

        # Convert datetime string to datetime object
        datetime_obj = datetime.strptime(datetime_str, '%Y_%m_%d_%H%M%S')

        # If the data is formatted in UTC, we have to add one hour to convert it to CET.
        # if metadata_in_utc:
        #    datetime_obj = datetime_obj + timedelta(hours=+2)

        # Format datetime object as string in desired format
        if hours_and_minutes_format:
            formatted_datetime_str = datetime_obj.strftime('%H:%M')  # only hours and minutes

        else:
            formatted_datetime_str = datetime_obj.strftime('%Y-%m-%d %H:%M:%S')  # hours, minutes, and seconds

        # Add the formatted datetime string to the dictionary for the current observation
        formatted_datetime_str_dictionary[observation] = formatted_datetime_str

    # Return the dictionary of formatted datetime strings for all observations
    return formatted_datetime_str_dictionary


def convert_observations_datetime_to_float(observations_datetime):
    """
    Convert observations' datetime strings to floating-point representation in hours.

    This function takes a list of datetime strings representing observations and converts them into floating-point
    values in hours. The resulting float values represent the time of day in hours (e.g., 9.25 for 09:15 AM).

    Parameters:
        observations_datetime (list): A list containing datetime strings of the observations.
                                      Format: ["YYYY-MM-DD HH:MM:SS", "YYYY-MM-DD HH:MM:SS", ...]

    Returns:
        list: A list of floating-point values representing the time of day in hours for each observation.

    Example:
        observations_datetime = ["2023-08-01 09:15:00", "2023-08-01 12:30:00", "2023-08-01 17:45:00"]

        time_in_hours_all_observations = convert_observations_datetime_to_float(observations_datetime)

        # time_in_hours_all_observations: [9.25, 12.5, 17.75]

    Note:
        - The input datetime strings in `observations_datetime` must be in the format "YYYY-MM-DD HH:MM:SS".
        - The function assumes that all observations have the same date.
    """
    time_in_hours_all_observations = []
    for observation, date in observations_datetime.items():
        time_string = date[11:]
        time_obj = datetime.strptime(time_string, '%H:%M:%S').time()
        delta = timedelta(hours=time_obj.hour, minutes=time_obj.minute, seconds=time_obj.second)
        time_in_hours = delta.total_seconds() / 3600
        time_in_hours_all_observations.append(time_in_hours)

    return time_in_hours_all_observations


def convert_ddmmyy_to_datetime(ddmmyy_string):
    # day format should go from 'DDMMYY' to 'YYYY-MM-DD'
    day = '20' + ddmmyy_string[-2:] + '-' + ddmmyy_string[2:4] + '-' + ddmmyy_string[:2]

    date_obj = datetime.strptime(day, '%Y-%m-%d')

    # Get the day of the year from the datetime object
    day_number = date_obj.timetuple().tm_yday

    return day_number


def calculate_hours_of_daylight(day_of_the_year, latitude):
    # Convert degrees to radians
    day_angle = math.radians(360 * (284 + day_of_the_year) / 365)
    latitude = math.radians(latitude)

    declination = math.radians(23.45 * math.sin(day_angle))
    hours_of_daylight = 2 / 15 * math.degrees(math.acos(-math.tan(latitude) * math.tan(declination)))
    return hours_of_daylight
