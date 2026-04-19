import numpy as np

from utils import folder_structure
from variables import *
from images.figure_variables import DPI
from corrections.general_corrections import convergent_temporal_and_directional_correction
import matplotlib.pyplot as plt
from images.main import plot_temperatures_of_field_corrections
from corrections.temporal_corrections.main import temporal_correct_multiple_days
from corrections.directional_corrections.dir_cor import *
from flow_structure_file_field_analysis import show_trd
from images.main import trd_plot, two_dtc_plot_multiple_days



def retrieve_corrections_dictionary():
    flights_dictionary, metadata_flights_dictionary = folder_structure.get_field_data(field_path=FIELD_BBT_PATH,
                                                                                      days_and_planes=DAYS_AND_PLANES)
    flights_dictionary = remove_incomplete_field(flights_dictionary)

    corrections_dict = {}
    fields_dict = {}

    for day, flights_dictionary_day in flights_dictionary.items():
        field_day = {day: flights_dictionary_day}
        metadata_day = {day: metadata_flights_dictionary[day]}

        corrections, fields = convergent_temporal_and_directional_correction(field_day, metadata_day)

        corrections_dict[day] = corrections
        fields_dict[day] = fields

    return corrections_dict, fields_dict, metadata_flights_dictionary


def plot_convergence_criterion_figure(corrections_dict):
    fig, ax = plt.subplots(dpi=DPI)
    for day in corrections_dict:
        iterations = [key for key in corrections_dict[day]['data log'].keys()]
        iterations_float = [float(iteration.replace('iteration ', '')) for iteration in iterations]
        criterion_values = [corrections_dict[day]['data log'][iteration]['criterion'] for iteration in
                            corrections_dict[day]['data log'].keys()]

        criterion_values[0] = np.nan
        ax.plot(iterations_float, criterion_values, label=day)

    ax.axhline(y=0.001, linestyle='--', color='k', label="Criterion limit")
    # Set x and y labels
    ax.set_xlabel('Iteration')
    ax.set_ylabel('Convergence criterion')
    # Format y-values as integers
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: '{:.0f}'.format(x)))

    # Set y-axis to a logarithmic scale
    ax.set_yscale('log')

    plt.legend()

    return None


def compare_initial_and_final_dtc(final_trd_cycle, flights_dictionary, metadata_flights_dictionary):
    # timestamps_plot = final_trd_cycle["timestamps"]
    # temperature_cycle_values = final_trd_cycle["temperatures"]
    # final_dtc_parameters = final_trd_cycle["dtc parameters"]
    # original_times = final_trd_cycle["original observation times"]
    # original_temperatures = final_trd_cycle["original observed temperatures"]

    new_dictionary ={}
    for day, day_dictionary in flights_dictionary.items():
        new_dictionary[day]=day_dictionary['first iteration']['initial'][day]

    _,_,_, init_cycle = temporal_correct_multiple_days(new_dictionary, metadata_flights_dictionary)
    two_dtc_plot_multiple_days(init_cycle,final_trd_cycle)





def plot_initial_and_final_corrections():
    corrections_dict, fields, metadata = retrieve_corrections_dictionary()
    final_trd_cycle = {}
    # iterate over days
    for i, (day, field_states) in enumerate(fields.items()):
        final_trd_cycle[day] = corrections_dict[day]["final temperatures cycles"][day]

        trd_coefficients = corrections_dict[day]["final trd coefficients"]
        trd_temperatures, kernel_temperatures = estimate_temperatures(trd_coefficients)
        trd_plot(trd_temperatures)

        single_corrections_field_states = field_states['first iteration']
        iterative_corrections_field_states = field_states['final correction']

        field_states = {"initial field": single_corrections_field_states["initial"],
                        "single corrected field": single_corrections_field_states["after directional correction"],
                        "iterativelly corrected field": iterative_corrections_field_states[
                            "after directional correction"]}

        fig = plot_temperatures_of_field_corrections(field_states=field_states, metadata_dict=metadata)


        corrections_field_states ={"single temporal correction": single_corrections_field_states["temporal correction"],
                        "single directional correction": single_corrections_field_states["directional correction"],
                        "iterativelly temporal correction": iterative_corrections_field_states[
                            "temporal correction"],
                        "iterativelly directional correction": iterative_corrections_field_states['directional correction']}
        fig = plot_temperatures_of_field_corrections(field_states=corrections_field_states, metadata_dict=metadata)


    compare_initial_and_final_dtc(final_trd_cycle,fields, metadata)

    plt.show()



def single_correction():
    # Obtain flight data and metadata
    flights_dictionary, metadata_flights_dictionary = \
        folder_structure.get_field_data(field_path=FIELD_BBT_PATH, days_and_planes=DAYS_AND_PLANES)
    crop_field_corrected, crop_field_original, initial_reference_temperature, temp_cycles=\
        temporal_correct_multiple_days(flights_dictionary,metadata_flights_dictionary)

    dir_cor_field={}
    trd_coefficients = {}
    for day, day_field in crop_field_corrected.items():

        trd_coefficients[day],_,_,_ = estimate_trd_coefficients_field({day:day_field})
        show_trd(trd_coefficients[day])

    plt.show()



plot_initial_and_final_corrections()