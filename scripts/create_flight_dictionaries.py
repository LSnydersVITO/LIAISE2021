import json
from data_retrieval.ftp_data_retrieval.access_ftp_data import create_dictionary_from_ftp_data
from data_retrieval.ftp_data_retrieval.save_data import save_campaign_dictionaries_to_folder
from config.variables import FOLDER_PATH_FLIGHT_DICTIONARIES
from data_retrieval.metadata import meta


def create_flight_dictionaries():

    with open("config/ftp_config.json") as config_file:
        ftp_config = json.load(config_file)

    observations_campaign = create_dictionary_from_ftp_data(ftp_config)
    save_campaign_dictionaries_to_folder(observations_campaign, pc_folder_path=FOLDER_PATH_FLIGHT_DICTIONARIES)


def create_metadata_dictionaries():
    meta.create_and_save_all_metadata()


if __name__ == "__main__":
    create_flight_dictionaries()
    print("create_flight_dictionaries executed")

    create_metadata_dictionaries()
    print("create_metadata_dictionaries executed")
