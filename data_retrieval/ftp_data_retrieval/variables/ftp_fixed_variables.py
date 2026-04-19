from data_retrieval.general_variables.general_variables_fixed import *

# region FTP SERVER
FTP_HOSTNAME = "commissioning.eopp.esa.int"
# FTP_HOSTNAME = "perseus.eopp.esa.int"
FTP_USERNAME = "mws-mag"
FTP_PASSWORD = "eUfNee3kd3FwyQms"
PORT = 22

TASI_STRING = "TASI"
LST_FILE_STRING = "LST.dat"
HDR_FILE_STRING = "LST.dat.hdr"

BBT_INSTEAD_OF_LST = True
ALTERNATIVE_FILE_STRING = "BBT.dat"
ALTERNATIVE_HDR_FILE_STRING = "BBT.dat.hdr"

BANDS_IN_FILE = {LST_STRING: 0,  # Temperature file band 0
                 BBT_STRING: 0,  # Temperature file band 0
                 VIEW_ZENITH_ANGLE_STRING: 0,  # Angle file band 0
                 VIEW_AZIMUTH_ANGLE_STRING: 1}  # Angle file band 1

CORRECTION_FACTOR = {LST_STRING: 1,  # correction factor based on envi unit of physical quantity
                     BBT_STRING: 1,
                     VIEW_ZENITH_ANGLE_STRING: 100,
                     VIEW_AZIMUTH_ANGLE_STRING: 10}

TIME_POSITION_STRING = {"start year": 5, "end year": 9,  # this dictionary shows the character position in the filename
                        "start month": 10, "end month": 12,
                        "start day": 13, "end day": 15,
                        "start hour": 16, "end hour": 18,
                        "start minute": 18, "end minute": 20,
                        "start second": 20, "end second": 22}

file_path_dict = {
    "campaign1": "SurfSense_2018/2018_SurfSense/01_Italy_Grosseto/02_Airborne_data/",
    "campaign2": "LIAISE_2021/TASI/RadioSounding/",
    "campaignOrbit": "LIAISE_2021/TASI/RadioSounding/20210717_Corn_HP/Orbit_am/TES/",
    "campaignPPcross": "/LIAISE_2021/TASI/RadioSounding/20210717_Corn_HP/PP_cross_am/TES/",
    "campaignPP": "/LIAISE_2021/TASI/RadioSounding/20210717_Corn_HP/PP_am/TES/",
    "campaignHP": "/LIAISE_2021/TASI/RadioSounding/20210717_Corn_HP/HP/TES/",
    "campaign1907PPam": "/LIAISE_2021/TASI/RadioSounding/20210719_AA/PP_am/TES/",
    "campaign1907PPamcross": "/LIAISE_2021/TASI/RadioSounding/20210719_AA/PP_cross_am/TES/",

    "1707PPam": "/LIAISE_2021/TASI/RadioSounding/20210717_Corn_HP/PP_am/TES/",
    "1707crossPPam": "/LIAISE_2021/TASI/RadioSounding/20210717_Corn_HP/PP_cross_am/TES/",
    "1707orbitam": "/LIAISE_2021/TASI/RadioSounding/20210717_Corn_HP/Orbit_am/TES/",
    "1707HP": "/LIAISE_2021/TASI/RadioSounding/20210717_Corn_HP/HP/TES/",

    "1907PPam": "/LIAISE_2021/TASI/RadioSounding/20210719_AA/PP_am/TES/",
    "1907PPpm": "/LIAISE_2021/TASI/RadioSounding/20210719_AA/PP_pm/TES/",
    "1907orbitam": "/LIAISE_2021/TASI/RadioSounding/20210719_AA/Orbit_am/TES/",
    "1907orbitpm": "/LIAISE_2021/TASI/RadioSounding/20210719_AA/Orbit_pm/TES/",
    "1907crossPPam": "/LIAISE_2021/TASI/RadioSounding/20210719_AA/PP_cross_am/TES/",
    "1907crossPPpm": "/LIAISE_2021/TASI/RadioSounding/20210719_AA/PP_cross_pm/TES/",

    "2207crossPPam": "/LIAISE_2021/TASI/RadioSounding/20210722_AA_HP/PP_cross_am/TES/",
    "2207PPam": "/LIAISE_2021/TASI/RadioSounding/20210722_AA_HP/PP_am/TES/",
    "2207orbitam": "/LIAISE_2021/TASI/RadioSounding/20210722_AA_HP/Orbit_am/TES/",
    "2207HP": "/LIAISE_2021/TASI/RadioSounding/20210722_AA_HP/HP/TES/",

    "2407crossPPam": "/LIAISE_2021/TASI/RadioSounding/20210724_AA/PP_cross_am/TES/",
    "2407PPam": "/LIAISE_2021/TASI/RadioSounding/20210724_AA/PP_am/TES/",
    "2407orbitam": "/LIAISE_2021/TASI/RadioSounding/20210724_AA/Orbit_am/TES/",
    "2407orbitpm": "/LIAISE_2021/TASI/RadioSounding/20210724_AA/Orbit_pm/TES/"

}
# endregion
