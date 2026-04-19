from data_retrieval.general_variables.general_variables_fixed import *
from data_retrieval.ftp_data_retrieval.access_ftp_data import create_dictionary_from_ftp_data
import utils.folder_structure
from data_retrieval.ftp_data_retrieval.save_data import save_campaign_dictionaries_to_folder
import copy


def load_flight_data(subfolder=None):
    """
    Load flight data from campaign dictionaries.

    Args:
        subfolder (str, optional): Subfolder name for specific data. Default is None.

    Returns:
        dict: Dictionary containing campaign data.
    """
    campaigns_all_days = CAMPAIGNS_DICTIONARY

    campaign_dictionary_bbt = {}
    # Process each day's campaign data and create the field dictionary for each campaign.
    for day in campaigns_all_days:
        if subfolder:
            sub_folder_day = subfolder + "_" + day
        else:
            sub_folder_day = None

        campaigns_one_day = campaigns_all_days[day]
        campaign_dict = utils.folder_structure.load_multiple_dictionaries(PC_FOLDER_PATH_FLIGHT_DICTIONARIES +
                                                                          day, campaigns_one_day,
                                                                          sub_folder=sub_folder_day)
        campaign_dictionary_bbt[day] = campaign_dict

    return campaign_dictionary_bbt


def retrieve_broadband_emissivity():
    """
    Calculate and retrieve broadband emissivity.

    Returns:
        dict: Dictionary containing broadband emissivity data.
    """
    lst = load_flight_data()
    bbt = load_flight_data(subfolder="BBT")

    broadband_emissivity = {}

    for day in lst:
        broadband_emissivity[day] = {}

        for plane in lst[day]:
            broadband_emissivity[day][plane] = {}

            for observation in lst[day][plane]:
                bbt_value = bbt[day][plane][observation]["BBT"]
                lst_copy = copy.deepcopy(lst[day][plane][observation])
                lst_copy["broadband emissivity"] = bbt_value / lst_copy["LST"]
                # Remove the "LST" key from lst_copy
                lst_copy.pop("LST", None)
                broadband_emissivity[day][plane][observation] = lst_copy

    return broadband_emissivity


def save_broadband_emissivity(broadband_emissivity):
    """
    Save broadband emissivity data to a specified folder.

    Args:
        broadband_emissivity (dict): Dictionary containing broadband emissivity data.

    Returns:
        None
    """
    for day in broadband_emissivity:
        save_campaign_dictionaries_to_folder(broadband_emissivity[day],PC_FOLDER_PATH_BE_DICTIONARIES)


def get_and_save_broadband_emissivity():
    """
    Calculate, retrieve, and save broadband emissivity data.

    Returns:
        None
    """
    broadband_emissivity = retrieve_broadband_emissivity()
    save_broadband_emissivity(broadband_emissivity)

    return None


# MIGHT BE BETTER TO CHANGE POSITION OF THIS FUNCTION
def create_and_save_broadband_bt_dictionary_from_ftp_data():
    """
    Create and save broadband brightness temperature dictionary from FTP data.

    Returns:
        dict: Dictionary containing broadband brightness temperature data.
    """
    # REMEMBER TO SET BBT to TRUE in variables file
    campaigns = [value for sublist in CAMPAIGNS_DICTIONARY.values() for value in sublist]
    observations_campaign = create_dictionary_from_ftp_data(campaigns)
    save_campaign_dictionaries_to_folder(observations_campaign,
                                         PC_FOLDER_PATH_BBT_DICTIONARIES)

    return observations_campaign
