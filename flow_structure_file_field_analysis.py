import utils.folder_structure
from corrections.directional_corrections.dir_cor import estimate_trd_coefficients_field, estimate_temperatures, \
    directionally_correct_field
from corrections.general_corrections import convergent_temporal_and_directional_correction
from corrections.temporal_corrections.main import temporal_correct_multiple_days
from images.main import *
from utils import folder_structure
from variables import *

# region TODOs
# Check whether the calculation of the statistics is justified.
# Check whether the combination of different planes and days is justified.
# endregion

# region SELECT WHICH FUNCTIONALITY YOU WANT TO USE WHEN IMPORTING THE FILE
execute_get_field_dictionary = False
execute_temporal_correction = False
execute_directional_correction = False
execute_convergent_temporal_and_directional_correction = False
execute_full_cycle = False


# endregion

# region CODE
# Load field dictionary
def get_field_dictionary():
    flights_dictionary, metadata_flights_dictionary = folder_structure.get_field_data(field_path=FIELD_BBT_PATH,
                                                                                      days_and_planes=DAYS_AND_PLANES)
    return flights_dictionary, metadata_flights_dictionary


def single_temporal_correction(flights_dictionary, metadata_flights_dictionary):
    temp_corrected_field, input_field, returned_reference_temperature, temp_cycles = \
        temporal_correct_multiple_days(flights_dictionary, metadata_flights_dictionary)

    return input_field, temp_corrected_field, returned_reference_temperature


def single_directional_correction(field):
    result = estimate_trd_coefficients_field(field, median_temperature_instead_of_mean=True)
    trd_coefficients = result[0]
    trd_temperatures, kernel_temperatures = estimate_temperatures(trd_coefficients)

    trd_plot(trd_temperatures)
    plt.show()
    return trd_coefficients, trd_temperatures


def directionally_correct_original_field_data(flights_dictionary, trd_coefficients):
    directionally_corrected_field = directionally_correct_field(flights_dictionary, trd_coefficients)
    return directionally_corrected_field


def iterative_temporal_and_directional_correction():
    field, metadata_dict = get_field_dictionary()
    corrections, fields = convergent_temporal_and_directional_correction(field, metadata_dict)
    fields = fields["final correction"]
    dtc_parameters = corrections["final temperatures cycles"]
    trd_coefficients = corrections["final trd coefficients"]
    temporal_and_directional_corrected_field = fields["after directional correction"]
    field_before_dir_corr = fields["before directional correction"]

    return dtc_parameters, trd_coefficients, temporal_and_directional_corrected_field, field_before_dir_corr


def show_dtc(dtc_parameters):
    dtc_plots_multiple_days(dtc_parameters)
    pass


def show_trd(trd_coefficients):
    trd_temperatures, kernel_temperatures = estimate_temperatures(trd_coefficients)
    print("The parametric model coefficients are: ")
    for coefficient_name, coefficient in trd_coefficients.items():
        print(f"{coefficient_name}: {coefficient}")
    trd_plot(trd_temperatures)
    pass


def save_simulation(trd_coefficients, dtc_parameters, field_before_correction, field_after_correction):
    utils.folder_structure.save_simulation(trd_coefficients, dtc_parameters,
                                           field_before_correction, field_after_correction)


def generate_full_field_trd_simulation():
    # Perform iteratively the temporal and directional correction
    dtc_parameters, trd_coefficients, iterative_corrected_field, field_before_temp_corr = \
        iterative_temporal_and_directional_correction()

    # Save the simulation
    save_simulation(trd_coefficients, dtc_parameters, field_before_temp_corr, iterative_corrected_field)
    return


# endregion

# region THIS PART DETERMINES WHICH FUNCTIONS ARE EXECUTED
if execute_get_field_dictionary:
    flights_dic, meta_dic = get_field_dictionary()
    if execute_temporal_correction:
        original_field, corrected_field, reference_temperature = single_temporal_correction(flights_dic, meta_dic)
        if execute_directional_correction:
            coefficients, temperatures = single_directional_correction(corrected_field)
            original_dir_corr_field = directionally_correct_original_field_data(flights_dic, coefficients)
    else:
        if execute_directional_correction:
            coefficients, temperatures = single_directional_correction(flights_dic)

if execute_convergent_temporal_and_directional_correction:
    iterative_temporal_and_directional_correction()

if execute_full_cycle:
    generate_full_field_trd_simulation()

# endregion

print('code finished')
