import os

import numpy as np
from spectral import *
from utils.arrays import replace_background_with_nan
from utils.sun import get_solar_angles
from access_ftp_data import connect_to_server
from utils import folder_structure


def create_dictionary_from_ftp_data(ftp_configuration_dictionary):
    # Make list of campaigns
    campaigns = [value for sublist in ftp_configuration_dictionary["ftp_campaigns"].values() for value in sublist]
    flights_dictionary = {}  # initialize flights_dictionary

    for campaign in campaigns:
        # Get subfolder path for the campaign
        subfolder_path = os.path.join(ftp_configuration_dictionary["ftp_folder_paths"][campaign],
                                      ftp_configuration_dictionary["ftp_subfolder"])

        # Assign structured dictionary
        flights_dictionary[campaign] = get_structured_dictionary_from_path(subfolder_path, ftp_configuration_dictionary)

        # Remove files in Pycharm directory
        folder_structure.remove_files_with_string(
            ftp_configuration_dictionary["string_to_identify_and_remove_file_from_python_dir"], safety_button=False)

    return flights_dictionary


def get_structured_dictionary_from_path(folder_path, ftp_configuration):
    """
    Retrieves data from FTP server files and organizes it into a structured dictionary.

    The function connects to the FTP server, retrieves various data arrays and metadata from each file,
    and stores them in a structured dictionary. The dictionary keys are based on the file numbers.

    Args:
        folder_path (str): The folder path string.

    Returns:
        dict: A structured dictionary with file numbers as keys and file data as values.

    """

    ftp_server_directory = connect_to_server(ftp_configuration, folder_path)

    ftp_filenames = get_directory_filenames(ftp_server=ftp_server_directory,
                                            filename_substring=ftp_configuration["ftp_desired_file"])

    structured_dictionary = {}  # Initialize dictionary

    for file_number in ftp_filenames:
        file_dictionary = {'filename': ftp_filenames[file_number]}

        # Connect to server
        ftp_server = connect_to_server(ftp_configuration, folder_path)

        temperature_array, metadata = get_image_array(ftp_server, ftp_filenames[file_number],
                                                      ftp_configuration, physical_quantity="temperature")

        file_dictionary[ftp_configuration["ftp_band_name"]] = temperature_array

        # Retrieve ZenithView angles array and metadata
        vza_array, metadata_angles = get_image_array(ftp_server, ftp_filenames[file_number], ftp_configuration,
                                                     physical_quantity="vza")

        # Retrieve AzimuthView angles array and metadata
        vaa_array, _ = get_image_array(ftp_server, ftp_filenames[file_number], ftp_configuration,
                                       physical_quantity="vaa")

        # Retrieve solar angles from file
        solar_zenith, solar_azimuth = get_solar_angles_from_file(ftp_filenames[file_number], metadata)

        # Create a dictionary for the current file
        file_dictionary.update({"metadata": metadata,
                                "metadata angles": metadata_angles,
                                "view zenith angle": vza_array,
                                "view azimuth angle": vaa_array,
                                "solar zenith angle": solar_zenith,
                                "solar azimuth angle": solar_azimuth})

        structured_dictionary.update({file_number: file_dictionary})

        # Close server
        ftp_server.close()

    return structured_dictionary


def get_directory_filenames(ftp_server, filename_substring):
    """
    Loads filenames containing filename_substring from the FTP server and returns them in a dictionary.

    The function retrieves the filenames from the FTP server and filters out the filenames that contain
    the filename_substring but do not contain the "hdr". It then stores the filenames in a dictionary with
    incrementing file numbers as keys.

    Args:
        ftp_server: ftplib FTP object connected to the FTP server.

    Returns:
        dict: A dictionary containing LST filenames with file numbers as keys.

    """
    data = {}
    file_number = 1
    for file in ftp_server.nlst():
        if filename_substring in file and ".hdr" not in file:
            data[file_number] = file
            file_number += 1

    return data


def get_image_array(ftp_folderpath, image_filename, ftp_configuration, physical_quantity):
    """
    This function retrieves an image from an FTP server, and processes the image to an array.

    Note the FTP server connection should be established before the function is used.

    Inputs:
    ftp_server
    filename: (string) name of the image file
    physical_quantity: (string) type of band to be retrieved, either "Temperature", "ZenithView", or "AzimuthView"

    Returns:
    image_array: (2D numpy array) the data of the processed image
    metadata: (dictionary) metadata of the image
    """

    if physical_quantity == "vza" or physical_quantity == "vaa":
        ftp_folderpath = ftp_folderpath.replace(ftp_configuration["ftp_subfolder"], "SCA")
        image_filename = image_filename.replace("g_atm." + ftp_configuration["ftp_desired_file"] + ".dat",
                                                "sca.bsq")

    ftp_server = connect_to_server(ftp_configuration, ftp_folderpath)

    with open(image_filename, "wb") as file:
        ftp_server.retrbinary(f"RETR {image_filename}", file.write)
    with open(image_filename + '.hdr', "wb") as file:
        ftp_server.retrbinary(f"RETR {image_filename + '.hdr'}", file.write)

    image = envi.open(image_filename + '.hdr', image_filename)
    image_array = image.read_band(ftp_configuration["ftp_files_band_numbers"][physical_quantity], True)
    image_array = image_array.astype(float)
    image_array = replace_background_with_nan(image_array)

    # correction factor based on envi unit of physical quantity
    image_array = image_array / ftp_configuration["ftp_files_correction_factors"][physical_quantity]

    if physical_quantity == "vaa":
        convert_sensor_to_pixel_perspective(image_array)

    elif physical_quantity == "vza":
        image_array = np.abs(image_array)

    return image_array, image.metadata


def convert_sensor_to_pixel_perspective(vaa_array_sensor):
    vaa_array_pixel = []

    for row in vaa_array_sensor:
        adjusted_row = []
        for element in row:
            if element < 180:
                adjusted_row.append(element + 180)
            else:
                adjusted_row.append(element - 180)
        vaa_array_sensor.append(adjusted_row)

    return vaa_array_sensor


def get_solar_angles_from_file(filename, metadata):
    """
    Retrieves solar angles from a file using the given metadata.

    The function extracts the required information from the metadata dictionary, including the map information
    containing the easting, northing, and zone number. It then calls the `get_solar_angles` function, passing the
    extracted information as arguments, to calculate and return the solar angles.

    Args:
        filename (str): The name of the file.
        metadata (dict): Metadata associated with the file.

    Returns:
        tuple: A tuple containing the solar zenith angle and solar azimuth angle.

    """

    return (get_solar_angles(filename,
                             east=float(metadata['map info'][3]),
                             north=float(metadata['map info'][4]),
                             number=float(metadata['map info'][7])))
