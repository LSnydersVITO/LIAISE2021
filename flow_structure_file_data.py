# region Import
from data_retrieval.ftp_data_retrieval.access_ftp_data import create_dictionary_from_ftp_data
from data_retrieval.ftp_data_retrieval.save_data import save_campaign_dictionaries_to_folder
from data_retrieval.fields import main
from data_retrieval.metadata import meta
from data_retrieval.general_variables.general_variables_fixed import *
from data_retrieval.general_variables.general_variables_tuneable import *

# endregion

# region Initialize which sections you want to execute
execute_access_ftp_server_statement = False
execute_create_field_dictionary_statement = False
execute_create_metadata_dictionary_statement = False


# endregion

# region Functions
# Generate and save data from ftp server to pc folders
def execute_access_ftp_server():
    campaigns = [value for sublist in CAMPAIGNS_DICTIONARY.values() for value in sublist]
    observations_campaign = create_dictionary_from_ftp_data(campaigns)
    return observations_campaign


def execute_save_observations_dictionary_to_pc(observations_dictionary, pc_folder_path=FOLDER_PATH_PROCESSED_DATA):
    save_campaign_dictionaries_to_folder(observations_dictionary, pc_folder_path)


# Create metadata dictionary from flight dictionaries and save to PC folder
def execute_create_metadata_dictionary():
    meta.create_and_save_all_metadata()


# Create field dictionary from flight dictionaries and save to PC folder
def execute_create_and_save_field_dictionary():
    if MULTIPLE_FIELDS:
        for field_number in FIELD_ID_NUMBERS:
            main.create_and_store_field_dictionary(field_number=field_number)
    else:
        main.create_and_store_field_dictionary(field=FIELD)


# endregion

# region Execution
if execute_access_ftp_server_statement:
    observations = execute_access_ftp_server()
    execute_save_observations_dictionary_to_pc(observations)

if execute_create_metadata_dictionary_statement:
    execute_create_metadata_dictionary()

if execute_create_field_dictionary_statement:
    execute_create_and_save_field_dictionary()

# endregion
