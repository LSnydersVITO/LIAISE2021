import os
from spectral import *

from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import BANDS_IN_FILE, CORRECTION_FACTOR
from utils.arrays import replace_background_with_nan
from utils.sun import get_solar_angles


def get_image_array(ftp_connection, image_filename, physical_quantity, remote_dir="", local_dir="."):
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

    # Build remote and local paths
    remote_img = image_filename if not remote_dir else f"{remote_dir.rstrip('/')}/{image_filename}"
    remote_hdr = image_filename + ".hdr" if not remote_dir else f"{remote_dir.rstrip('/')}/{image_filename}.hdr"

    os.makedirs(local_dir, exist_ok=True)
    local_img = os.path.join(local_dir, image_filename)
    local_hdr = os.path.join(local_dir, image_filename + ".hdr")

    # Download data and header over SFTP
    ftp_connection.get(remote_img, local_img)
    ftp_connection.get(remote_hdr, local_hdr)

    # with open(image_filename, "wb") as file:
    #     ftp_connection.retrbinary(f"RETR {image_filename}", file.write)
    # with open(image_filename + '.hdr', "wb") as file:
    #     ftp_connection.retrbinary(f"RETR {image_filename + '.hdr'}", file.write)

    image = envi.open(image_filename + '.hdr', image_filename)
    image_array = image.read_band(BANDS_IN_FILE[physical_quantity], True)
    image_array = image_array.astype(float)
    image_array = replace_background_with_nan(image_array)

    # correction factor based on envi unit of physical quantity
    image_array = image_array / CORRECTION_FACTOR[physical_quantity]
    return image_array, image.metadata


def get_view_angles(ftp_server, filename, folderpath, view_angle_direction):
    """
    Retrieves view angles from the FTP server for a specific file and view angle direction.

    The function modifies the folder path and filename to obtain the corresponding view angle file.
    It then connects to the FTP server, navigates to the updated folder path, and retrieves the view angle image
    array and metadata using the modified filename and view angle direction.

    Args:
        ftp_server: ftplib FTP object connected to the FTP server.
        folderpath (str): The original folder path containing the image file.
        filename (str): The original filename of the image file.
        view_angle_direction (str): The desired view angle direction ("ZenithView" or "AzimuthView").

    Returns:
        numpy.ndarray: The view angle image array.
        dict: Metadata associated with the view angle image.

    """

    if "TES" in folderpath:
        folderpath_scan_angle = folderpath.replace("TES", "SCA")
        filename_scan_angle = filename.replace("g_atm.LST.dat", "sca.bsq")

    elif "BBT" in folderpath:
        folderpath_scan_angle = folderpath.replace("BBT", "SCA")
        filename_scan_angle = filename.replace("g_atm.BBT.dat", "sca.bsq")

    else:
        return

    ftp_server.chdir(folderpath_scan_angle)

    angles_image_array, angles_metadata = get_image_array(ftp_server, filename_scan_angle, view_angle_direction)

    return angles_image_array, angles_metadata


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
