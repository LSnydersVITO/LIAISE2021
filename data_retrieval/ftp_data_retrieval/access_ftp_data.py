import ftplib
import paramiko

from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import *
from data_retrieval.ftp_data_retrieval.variables.ftp_tuneable_variables import *

from utils import folder_structure

import data_retrieval.ftp_data_retrieval.process_data as process


def create_dictionary_from_ftp_data(campaigns_list: list):
    """
    Creates a dictionary from FTP data for each campaign in the given list.

    Args:
        campaigns_list (list): A list of campaigns. Each campaign is specificed by a string.

    Returns:
        dict: A dictionary where each campaign is a key and its corresponding
              structured dictionary with data is the value, obtained from the function
              `create_single_dictionary_from_ftp_data`.

    Example:
        >>> campaigns = ['campaign1', 'campaign2', 'campaign3']
        >>> create_dictionary_from_ftp_data(campaigns)
        {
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
    """
    full_dict = {}
    for campaign in campaigns_list:
        full_dict[campaign] = create_single_dictionary_from_ftp_data(campaign)
    return full_dict


def create_single_dictionary_from_ftp_data(campaign: str = None):
    """
    Connects to an FTP server, loads LST files from the server using the connected FTP server object,
    and returns a structured dictionary based on the loaded data.

    Args:
        campaign: (str) optional parameter to specify the campaign.
        A list with campaigns can be found in file_path_dict in fixed_variables. The default is None.
        If not specified, the campaign specified in tuneable parameters is chosen.

    Returns:
        structured_data (dict): a dictionary containing information about each LST data file in the campaign.
        The dictionary is organized as follows:
        {
        lstNumber1: {
        "Filename": filename1,
        "LST": lst_array1,
        "Metadata": metadata1,
        "ViewZenithAngle": zenith_array1,
        "ViewAzimuthAngle": azimuth_array1,
        "SolarZenithAngle": solar_zenith1,
        "SolarAzimuthAngle": solar_azimuth1
        },
        lstNumber2: {...}
        }

    Raises:
        ftplib.error_perm: If there is an error during the connection to the FTP server,
          loading the LST files, or generating the structured dictionary.
    """
    if campaign:
        folder_path = file_path_dict[campaign]
    else:
        folder_path = file_path_dict[CAMPAIGN]

    if BBT_INSTEAD_OF_LST:
        folder_path = folder_path.replace('TES', 'BBT')

    ftp_server = connect_to_server(folder_path)

    if BBT_INSTEAD_OF_LST:
        file_names = load_alternative_filenames(ftp_server)
    else:
        file_names = load_lst_filenames(ftp_server)

    structured_data = get_structured_dictionary(file_names, folder_path)
    folder_structure.remove_files_with_string(TASI_STRING, safety_button=False)

    return structured_data


def connect_to_server(ftp_folder_path):
    """
    Connects to an FTP server, sets the encoding to UTF-8, changes the working directory,
    and returns the connected FTP server object.

    Returns:
    - ftp_server: An FTP server object connected to the server specified by FTP_HOSTNAME,
    FTP_USERNAME, and FTP_PASSWORD. The working directory is set to file_path_dict[campaign].

    Raises:
    - ftplib.error_perm: If there is an error during the connection, encoding setup, or
      working directory change.
    """
    # # Create SSH client
    client = paramiko.SSHClient()
    # Accept the server host key the first time.
    # For production, load known_hosts and pin the host key.
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    # Connect over SSH
    client.connect(FTP_HOSTNAME, port=PORT, username=FTP_USERNAME, password=FTP_PASSWORD, timeout=30)

    # Open SFTP subsystem
    ftp_server = client.open_sftp()
    ftp_server.chdir(ftp_folder_path)
    # ftp_server = ftplib.FTP_TLS(FTP_HOSTNAME, FTP_USERNAME, FTP_PASSWORD)
    # ftp_server.encoding = "utf-8"
    # ftp_server.cwd(ftp_folder_path)
    return ftp_server


def load_lst_filenames(ftp_server):
    """
    Loads LST filenames from the FTP server and returns them in a dictionary.

    The function retrieves the filenames from the FTP server and filters out the filenames that contain
    the LST_STRING but do not contain the HDR_STRING. It then stores the filenames in a dictionary with
    incrementing file numbers as keys.

    Args:
        ftp_server: ftplib FTP object connected to the FTP server.

    Returns:
        dict: A dictionary containing LST filenames with file numbers as keys.

    """
    data = {}
    file_number = 1
    for file in ftp_server.nlst():
        if LST_FILE_STRING in file and HDR_FILE_STRING not in file:
            data[file_number] = file
            file_number += 1

    return data


def load_alternative_filenames(ftp_server):
    """
    Loads alternative filenames from the FTP server and returns them in a dictionary.

    The function retrieves the filenames from the FTP server and filters out the filenames that contain
    the ALTERNATIVE_FILE_STRING but do not contain the HDR_STRING. It then stores the filenames in a dictionary with
    incrementing file numbers as keys.

    Args:
        ftp_server: ftplib FTP object connected to the FTP server.

    Returns:
        dict: A dictionary containing LST filenames with file numbers as keys.

    """
    data = {}
    file_number = 1
    for file in ftp_server.listdir():
        if ALTERNATIVE_FILE_STRING in file and ALTERNATIVE_HDR_FILE_STRING not in file:
            data[file_number] = file
            file_number += 1

    return data


def get_structured_dictionary(ftp_filenames, folder_path):
    """
    Retrieves data from FTP server files and organizes it into a structured dictionary.

    The function connects to the FTP server, retrieves various data arrays and metadata from each file,
    and stores them in a structured dictionary. The dictionary keys are based on the file numbers.

    Args:
        ftp_filenames (dict): A dictionary containing the FTP filenames, with file numbers as keys.
        folder_path (str): The folder path string.

    Returns:
        dict: A structured dictionary with file numbers as keys and file data as values.


    """

    structured_dictionary = {}  # Initialize dictionary

    for file_number in ftp_filenames:
        ftp_server = connect_to_server(folder_path)

        # Retrieve LST array and metadata
        if BBT_INSTEAD_OF_LST:
            bbt_array, metadata = process.get_image_array(ftp_server, ftp_filenames[file_number],
                                                          physical_quantity=BBT_STRING)
            file_dictionary = {FILENAME_STRING: ftp_filenames[file_number],
                               BBT_STRING: bbt_array}
        else:
            lst_array, metadata = process.get_image_array(ftp_server, ftp_filenames[file_number],
                                                          physical_quantity=LST_STRING)
            file_dictionary = {FILENAME_STRING: ftp_filenames[file_number],
                               LST_STRING: lst_array}

        # Retrieve ZenithView angles array and metadata
        zenith_array, metadata_angles = process.get_view_angles(ftp_server, ftp_filenames[file_number], folder_path,
                                                                VIEW_ZENITH_ANGLE_STRING)

        # Retrieve AzimuthView angles array and metadata
        azimuth_array, metadata_angles = process.get_view_angles(ftp_server, ftp_filenames[file_number], folder_path,
                                                                 VIEW_AZIMUTH_ANGLE_STRING)

        # Retrieve solar angles from file
        solar_zenith, solar_azimuth = process.get_solar_angles_from_file(ftp_filenames[file_number], metadata)

        # Create a dictionary for the current file
        file_dictionary.update({
            METADATA_STRING: metadata,
            METADATA_ANGLES_STRING: metadata_angles,
            VIEW_ZENITH_ANGLE_STRING: zenith_array,
            VIEW_AZIMUTH_ANGLE_STRING: azimuth_array,
            SOLAR_ZENITH_ANGLE_STRING: solar_zenith,
            SOLAR_AZIMUTH_ANGLE_STRING: solar_azimuth})

        structured_dictionary.update({file_number: file_dictionary})
        ftp_server.close()

    return structured_dictionary
