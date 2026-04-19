from variables import FIELD_CORNERS_PATH
# FTP DATA RETRIEVAL VARIABLES

CAMPAIGNS_DICTIONARY = {"190721": ["1907PPam", "1907PPpm", "1907orbitam", "1907orbitpm", "1907crossPPam",
                                   "1907crossPPpm"],
                        "220721": ["2207crossPPam", "2207PPam", "2207orbitam", "2207HP"],
                        "240721": ["2407PPam", "2407crossPPam", "2407orbitam", "2407orbitpm"]
                        }
CAMPAIGNS_DICTIONARY = {"190721": ["1907PPam"]}
    # , "1907PPpm", "1907orbitam", "1907orbitpm", "1907crossPPam",
    #                                "1907crossPPpm"],
    #                     "220721": ["2207crossPPam", "2207PPam", "2207orbitam", "2207HP"],
    #                     "240721": ["2407PPam", "2407crossPPam", "2407orbitam", "2407orbitpm"]
    #                     }
FIELD_CORNERS_PATH = FIELD_CORNERS_PATH

# The VZA has an offset of 180° because the plane is the reference system instead of the pixel
VIEW_AZIMUTH_ANGLE_OFFSET = 180

# DO NOT INCLUDE IN SAVE TEXT FILES
PC_FOLDER_PATH_FLIGHT_DICTIONARIES = \
    r"C:\Users\SNYDERSL\OneDrive - VITO\Documenten\SwathSense\LIAISE\processed_data\flight_dictionaries/"
PC_FOLDER_PATH_BBT_DICTIONARIES = r"C:\Users\SNYDERSL\OneDrive - VITO\Documenten\SwathSense\LIAISE\processed_data" \
                                   r"\flight_dictionaries\BBT"
PC_FOLDER_PATH_BE_DICTIONARIES = r"C:\Users\SNYDERSL\OneDrive - VITO\Documenten\SwathSense\LIAISE\processed_data\
                                    flight_dictionaries\broadband_emissivity"

BROADBAND_EMISSIVITY_SUBFOLDER_NAME = "broadband_emissivity"

BROADBAND_EMISSIVITY_STRING = "broadband emissivity"
# region ENVI FILE
FILENAME_STRING = "filename"
LST_STRING = "LST"
BBT_STRING = "BBT"
METADATA_STRING = "metadata"
METADATA_ANGLES_STRING = "metadata angles"
VIEW_ZENITH_ANGLE_STRING = "view zenith angle"
VIEW_AZIMUTH_ANGLE_STRING = "view azimuth angle"
SOLAR_ZENITH_ANGLE_STRING = "solar zenith angle"
SOLAR_AZIMUTH_ANGLE_STRING = "solar azimuth angle"
MAP_INFO_STRING = "map info"
EAST_NUMBER_POSITION = 3
NORTH_NUMBER_POSITION = 4
PIXEL_SIZE_POSITION = 5
# endregion

TIME_STRING = "time"

X_STRING = "column"
Y_STRING = "row"

# region filename to time
# Based on the filename, e.g. 'TASI_YYYY_MM_DD_HHMMSS_g_atm.LST.dat', the position of the numbers in the string
# is determined (S = Start, E = End)
YEAR_S = 5
YEAR_E = 9
MONTH_S = 10
MONTH_E = 12
DAY_S = 13
DAY_E = 15
HOUR_S = 16
HOUR_E = 18
MINUTE_S = 18
MINUTE_E = 20
SECOND_S = 20
SECOND_E = 22
# endregion

# DO NOT INCLUDE IN SAVE TEXT FILES (end)
