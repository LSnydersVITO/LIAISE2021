from utils import folder_structure


def save_campaign_dictionaries_to_folder(campaigns_dict, pc_folder_path):
    """
    Saves campaign dictionaries to a specified folder path on a PC.
    Each campaign is a different file specified by the keys in campaigns_dict

    Args:
        campaigns_dict (dict): A dictionary containing campaign names as keys and
                               their corresponding dictionaries as values.
        pc_folder_path (str): The path of the folder on the PC where the campaign
                              dictionaries will be saved.

    Returns:
        None

    Example:
        >>> campaigns = {
               'campaign1': {lstNumber1: {"Filename": filename1,
                                          "LST": lst_array1,
                                          "Metadata": metadata1,
                                          "ViewZenithAngle": zenith_array1,
                                          "ViewAzimuthAngle": azimuth_array1,
                                          "SolarZenithAngle": solar_zenith1,
                                          "SolarAzimuthAngle": solar_azimuth1},
                            lstNumber2: {...},
                            ...},
               'campaign2': {...},
               'campaign3': {...}
            }
        >>> save_campaign_dictionaries_to_folder(campaigns, '/path/to/folder')
        # Saves the campaign dictionaries as pickled files in the '/path/to/folder' directory.
    """

    for campaign in campaigns_dict:
        folder_path = pc_folder_path
        folder_structure.save_dictionary_pickle(dictionary=campaigns_dict[campaign],
                                                folder_path=folder_path,
                                                filename=campaign)
