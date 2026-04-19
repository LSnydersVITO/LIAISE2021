from data_retrieval.general_variables.general_variables_tuneable import FIELD, FIELD_ID_NUMBER

# GENERAL VARIABLES

FIELD = FIELD

DAY1907 = {'190721': ['PPam', 'orbitam', 'crossPPam', 'PPpm', 'orbitpm', 'crossPPpm']}
DAY2207 = {'220721': ['PPam', 'orbitam', 'crossPPam']}
DAY2407 = {'240721': ['PPam', 'orbitam', 'crossPPam', 'orbitpm']}

DAYS_AND_PLANES = {**DAY1907, **DAY2207, **DAY2407}

# DO NOT INCLUDE IN SAVE TEXT FILES
MODELS_FOLDER = "TRD_models"
GENERAL_VARIABLES_FOLDER_PATH = r"C:\Users\SNYDERSL\PycharmProjects\swathsense\variables.py"
FIGURE_VARIABLES_FOLDER_PATH = r"C:\Users\SNYDERSL\PycharmProjects\swathsense\images\figure_variables.py"
DATA_RETRIEVAL_FIXED_VARIABLES_FOLDER_PATH = r"C:\Users\SNYDERSL\PycharmProjects\swathsense\data_retrieval" \
                                             r"\general_variables\general_variables_fixed.py"
DATA_RETRIEVAL_TUNEABLE_VARIABLES_FOLDER_PATH = r"C:\Users\SNYDERSL\PycharmProjects\swathsense\data_retrieval" \
                                                r"\general_variables\general_variables_tuneable.py"
TRD_VARIABLES = r"C:\Users\SNYDERSL\PycharmProjects\swathsense\corrections\directional_corrections\dir_variables.py"
DTC_VARIABLES = r"C:\Users\SNYDERSL\PycharmProjects\swathsense\corrections\temporal_corrections\temp_corr_variables.py"

TEST_DATA_VARIABLES_FOLDER_PATH = \
    r"C:\Users\SNYDERSL\PycharmProjects\swathsense\model_validation\training_and_test_variables.py"

FIELD_CORNERS_PATH = r"C:\Users\SNYDERSL\OneDrive - VITO\Documenten\SwathSense\LIAISE\processed_data\fields" \
                     r"\crop_field_corners.xlsx"

FOLDER_FIELDS_PATH = r"C:\Users\SNYDERSL\OneDrive - VITO\Documenten\SwathSense\LIAISE\processed_data\fields"
FIELD_PATH = FOLDER_FIELDS_PATH + "/" + FIELD
FIELD_TRD_PATH = FIELD_PATH + "/" + MODELS_FOLDER
FIELD_OBSERVATIONS_PATH = FIELD_PATH + "/Observations"
FIELD_EMISSIVITIES_PATH = FIELD_PATH + "/Emissivity"
FIELD_BBT_PATH = FIELD_PATH + "/BBT"

META_FOLDER_PATH = r"C:\Users\SNYDERSL\OneDrive - VITO\Documenten\SwathSense\LIAISE\processed_data\metadata"
# DO NOT INCLUDE IN SAVE TEXT FILES (end)
