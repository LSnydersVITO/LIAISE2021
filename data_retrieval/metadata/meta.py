from data_retrieval.general_variables.general_variables_fixed import *
from data_retrieval.general_variables.general_variables_tuneable import *
import utils.folder_structure


def create_and_save_all_metadata():
    """
    Create and save metadata for all flights on different days.

    This function iterates through a dictionary containing flight data grouped by days,
    and creates metadata for each flight using the `create_metadata` function.
    The metadata is then saved using the `save_metadata` function.

    Note:
    The flight data should be in the format of a nested dictionary with each inner dictionary
    representing an observation and containing the 'metadata' key with relevant metadata.

    """
    campaigns_all_days = CAMPAIGNS_DICTIONARY
    for day, campaigns_one_day_list in campaigns_all_days.items():
        campaigns_one_day_dict = utils.folder_structure.load_multiple_dictionaries(PC_FOLDER_PATH_FLIGHT_DICTIONARIES +
                                                                                   day, campaigns_one_day_list)
        for flight_name, flight in campaigns_one_day_dict.items():
            metadata = create_metadata(flight)
            save_metadata(metadata, flight_name, day)


def create_metadata(flight_data):
    """
    Create a metadata dictionary from the given flight data.

    Parameters:
        flight_data (dict): A dictionary containing flight data where each key represents an observation index
                            and the corresponding value is a dictionary containing the 'metadata' for that observation.

    Returns:
        dict: A dictionary with keys in the format 'Observation X' (X being the index) and
              corresponding metadata as values.
    """
    meta_dictionary = {}
    for index, observation in flight_data.items():
        meta_dictionary['Observation ' + str(index)] = observation['metadata']

    return meta_dictionary


def save_metadata(metadata, flight, day):
    """
    Save the metadata dictionary to a pickle file.

    Parameters:
        metadata (dict): The metadata dictionary to be saved.
        flight (str): The name of the flight.
        day (str): The day when the flight took place (used as a sub-folder).

    """
    metadata_path = FOLDER_PATH_PROCESSED_DATA + "/metadata" + "/" + day
    metadata_name = flight
    utils.folder_structure.save_dictionary_pickle(metadata, metadata_path, metadata_name)

