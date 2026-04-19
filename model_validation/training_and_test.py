import copy

from utils import folder_structure
from variables import *
from corrections.directional_corrections import dir_cor
from corrections.temporal_corrections.main import temporal_correct_single_day, temporal_correct_multiple_days
from utils.folder_structure import extract_coefficients
from model_validation.training_and_test_variables import *


def get_directional_corrected_test_data_from_training_data():
    """
    Get directional and temporal corrected test data based on training data trd_coefficients.

    Returns:
        tuple: A tuple containing five elements:
               - The first dictionary contains temporal corrected test data.
               - The second dictionary contains directional and temporal corrected test data.
               - The metadata for the test data.
               - The TRD coefficients obtained from training data.
               - The temporal cycles for each test day
    """
    # Extract trd_coefficients from training data
    trd_coefficients = extract_coefficients(TRAINING_DATA_COEFFICIENTS_FILEPATH)

    # Load angles and temperatures from test data
    flights, metadata = folder_structure.get_field_data(FIELD_OBSERVATIONS_PATH, TEST_DAY_AND_PLANES)

    # Apply directional correction without temporal correction
    dir_corrected_field_without_temporal_correction = dir_cor.directionally_correct_field(copy.deepcopy(flights),
                                                                                          trd_coefficients)

    # Apply DTC correction once to get parameters and apply it to original data
    _, _, ref_temperature, temp_cycles = temporal_correct_multiple_days(dir_corrected_field_without_temporal_correction,
                                                                        metadata)

    # Apply DTC correction again with obtained DTC on original data (without TRD correction) and get temporal
    # corrected data
    original_field, temporal_corrected_field, _ = temporal_correct_single_day(flights[TEST_DAY], metadata[TEST_DAY],
                                                                              ref_temperature,
                                                                              temp_cycles[TEST_DAY])
    temporal_corrected_field = {TEST_DAY: temporal_corrected_field}

    # Apply TRD correction on temporal corrected test data.
    directional_and_temporal_corrected_field = \
        dir_cor.directionally_correct_field(copy.deepcopy(temporal_corrected_field), trd_coefficients)

    return temporal_corrected_field, directional_and_temporal_corrected_field, metadata, trd_coefficients, temp_cycles
