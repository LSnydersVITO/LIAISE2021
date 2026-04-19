import utils.other
from corrections.temporal_corrections.dtc import ground
from utils import folder_structure
from utils.other import remove_incomplete_field
from variables import *
from images import main
from corrections.temporal_corrections.temp_corr_variables import *
import numpy as np
from corrections.temporal_corrections.dtc.dtc import diurnal_cycle_function
from corrections.temporal_corrections.dtc.airborne import get_flight_times_and_temperatures
from corrections.temporal_corrections.main import temporal_correct_single_day
from corrections.temporal_corrections.dtc import airborne
from images.figure_variables import DPI, FIGSIZE
from corrections.temporal_corrections.main import temporal_correct_multiple_days
from corrections.directional_corrections.dir_cor import estimate_individual_trd_coefficients_field_for_multiple_days,\
    estimate_temperatures
from images.main import trd_plot

from matplotlib import pyplot as plt


# region support functions

def init():
    # Obtain flight data and metadata
    flights_dictionary, metadata_flights_dictionary = \
        folder_structure.get_field_data(field_path=FIELD_BBT_PATH, days_and_planes=DAYS_AND_PLANES)

    # Generate plane dictionary from flight dictionary
    planes = utils.other.generate_plane_dictionary_from_flight_dictionary(flights_dictionary)

    # Generate time values for DTC curve
    dtc_time_values = np.linspace(DTC_START_TIME_DECIMAL, DTC_STOP_TIME_DECIMAL, 1000)

    # Get airborne times and temperatures
    times_and_temperatures_airborne = get_flight_times_and_temperatures(planes, flights_dictionary,
                                                                        metadata_flights_dictionary)

    return planes, times_and_temperatures_airborne, flights_dictionary, metadata_flights_dictionary, dtc_time_values


def all_dtc_cycles(planes, flights_dictionary, metadata_flights_dictionary):
    # Extract temperature cycles from ground measurements
    temp_cycles_ground = ground.get_temperature_cycles_from_ground_measurements(planes)

    # Extract dtc from airborne measurements
    temp_cycles_air_single = airborne.get_temperature_cycles_from_airborne_measurements(planes, flights_dictionary,
                                                                                        metadata_flights_dictionary)

    # Extract airborne iterative DTC coefficients from file
    dtc_parameters_iterative = folder_structure.extract_dtc_coefficients(
        r"C:\Users\SNYDERSL\OneDrive - VITO\Documenten\SwathSense\LIAISE\processed_data\fields\field1\TRD_models"
        r"\vin_base_chen\training\190721_220721_240721\coefficients.txt")

    return temp_cycles_ground, temp_cycles_air_single, dtc_parameters_iterative


# endregion


def figure_different_dtcs(ground_dtc=True, airborne_dtc_single=True,
                          airborne_dtc_iterative=True):
    """
    Generate figures comparing different DTC (Diurnal Temperature Correction) methods.

    This function obtains flight data and metadata, extracts temperature cycles from ground measurements,
    creates figures for ground DTC plots, extracts airborne DTC coefficients from a file, generates time values
    for DTC curves, and plots various DTC-related data.

    :param airborne_dtc_iterative:
    :param airborne_dtc_single:
    :param ground_dtc:
    """
    # region initialise

    planes, times_and_temperatures_airborne, flights_dictionary, metadata_flights_dictionary, dtc_time_values = init()

    temp_cycles_ground, temp_cycles_airborne_single, dtc_parameters_iterative = \
        all_dtc_cycles(planes, flights_dictionary, metadata_flights_dictionary)

    dtc_parameters_single = \
        {day: tuple(data['dtc parameters']) for day, data in temp_cycles_airborne_single.items()}

    base_temp_cycles = temp_cycles_ground if ground_dtc else temp_cycles_airborne_single
    base_figures = main.dtc_plots_multiple_days(base_temp_cycles)

    # Generate y-values for the fitted curve using the diurnal_cycle_function and the optimized parameters
    dtc_temperature_values_iterative = {}
    for i, day in enumerate(planes):
        ax = base_figures.axes[i]
        ax.collections[0].set_label('in-situ BBT')
        ax.lines[0].set_label('in-situ dtc')

        # Scatter plot for observed LST
        ax.scatter(times_and_temperatures_airborne[day]['observation times'],
                   times_and_temperatures_airborne[day]['observed temperatures'], color='g', label='airborne BBT')

        # Plot for airborne dtc
        if airborne_dtc_single:
            par_single = dtc_parameters_single[day]
            dtc_temperature_values_single = diurnal_cycle_function(dtc_time_values, par_single[0], par_single[1],
                                                                   par_single[2], par_single[3])
            ax.plot(dtc_time_values, dtc_temperature_values_single, color='g', label='airborne dtc')

        # Plot for iterative airborne dtc
        if airborne_dtc_iterative:
            par_iterative = dtc_parameters_iterative[day]
            dtc_temperature_values_iterative[day] = diurnal_cycle_function(dtc_time_values, par_iterative[0],
                                                                           par_iterative[1], par_iterative[2],
                                                                           par_iterative[3])
            ax.plot(dtc_time_values, dtc_temperature_values_iterative[day], color='g',
                    label='airborne dtc (iterative approach)',
                    ls='--')

        # Set plot limits and legend
        ax.set_xlim(7, 16)
        ax.set_ylim(288, 310)
        plt.legend(loc="right", framealpha=0.75)

    # Display the plots
    plt.show()


def scatter_plots_after_different_dtc_corrections(ground_correction=False, airborne_single_correction=True,
                                                  airborne_iterative_correction=True):
    """
    Generate scatter plots comparing observed brightness temperatures with different DTC corrections.

    This function initializes data, gets original scatters, extracts temperature cycles from ground and airborne
    measurements, extracts airborne iterative DTC coefficients from a file, and plots scatter data.

    """
    # Initialize data
    planes, times_and_temperatures_airborne, flights_dictionary, metadata_flights_dictionary, _ = init()

    temp_cycles_ground, temp_cycles_air, dtc_parameters = all_dtc_cycles(planes, flights_dictionary,
                                                                         metadata_flights_dictionary)

    # Create one figure with three subplots, one for each day
    fig, axs = plt.subplots(3, 1, dpi=DPI, figsize=FIGSIZE)

    reference_temperature = 308
    for i, day in enumerate(temp_cycles_ground):
        if ground_correction:
            crop_field_original_day, crop_field_corrected_day_ground, initial_reference_temperature = \
                temporal_correct_single_day(flights_dictionary[day], metadata_flights_dictionary[day],
                                            initial_reference_temperature=reference_temperature,
                                            temperature_cycle_day=temp_cycles_ground[day])

            times_and_temperatures_ground_corrected = get_flight_times_and_temperatures({day: planes[day]}, {
                day: crop_field_corrected_day_ground}, {day: metadata_flights_dictionary[day]})
            axs[i].scatter(times_and_temperatures_ground_corrected[day]['observation times'],
                           times_and_temperatures_ground_corrected[day]['observed temperatures'], color='b',
                           label='ground corrected Tb')

        if airborne_single_correction:
            crop_field_original_day, crop_field_corrected_day_air, initial_reference_temperature = \
                temporal_correct_single_day(flights_dictionary[day], metadata_flights_dictionary[day],
                                            initial_reference_temperature=reference_temperature,
                                            temperature_cycle_day=temp_cycles_air[day])

            times_and_temperatures_airborne_corrected = get_flight_times_and_temperatures({day: planes[day]}, {
                day: crop_field_corrected_day_air}, {day: metadata_flights_dictionary[day]})

            axs[i].scatter(times_and_temperatures_airborne_corrected[day]['observation times'],
                           times_and_temperatures_airborne_corrected[day]['observed temperatures'], color='k',
                           label='airborne corrected BBT')

        if airborne_iterative_correction:
            crop_field_original_day, crop_field_corrected_day_iterative_airborne, initial_reference_temperature = \
                temporal_correct_single_day(flights_dictionary[day], metadata_flights_dictionary[day],
                                            initial_reference_temperature=reference_temperature,
                                            temperature_cycle_day={"dtc parameters": dtc_parameters[day]})

            times_and_temperatures_iterative_airborne_corrected = \
                get_flight_times_and_temperatures({day: planes[day]},
                                                  {day: crop_field_corrected_day_iterative_airborne},
                                                  {day: metadata_flights_dictionary[day]})

            axs[i].scatter(times_and_temperatures_iterative_airborne_corrected[day]['observation times'],
                           times_and_temperatures_iterative_airborne_corrected[day]['observed temperatures'], color='k',
                           label='iterative airborne corrected Tb', facecolors='white')

        axs[i].set_ylabel('Temperature [K]')
        axs[i].set_title(f'Day {day}')

        # Scatter plot for observed LST and corrected versions
        axs[i].scatter(times_and_temperatures_airborne[day]['observation times'],
                       times_and_temperatures_airborne[day]['observed temperatures'], color='g',
                       label='airborne BBT')
        axs[i].axhline(y=reference_temperature, color='gray', linestyle='--',
                       label=f'reference temperature ({reference_temperature} K)')

        axs[i].set_xlim(10.1, 14.6)
        axs[i].set_ylim(288, 310)
        if i != 2:
            axs[i].set_xticks([])

    axs[2].set_xlabel('Time [h]')
    plt.legend(loc="lower right")
    plt.tight_layout()

    plt.show()
    return


def trd_figures_after_single_correction():
    flights_dictionary, metadata_flights_dictionary = folder_structure.get_field_data(field_path=FIELD_BBT_PATH,
                                                                                      days_and_planes=DAYS_AND_PLANES)

    flights_dictionary= remove_incomplete_field(flights_dictionary)

    temp_corrected_field, input_field, returned_reference_temperature, temp_cycles = \
        temporal_correct_multiple_days(flights_dictionary, metadata_flights_dictionary)

    result = estimate_individual_trd_coefficients_field_for_multiple_days(
        temp_corrected_field, median_temperature_instead_of_mean=True)

    for day in result:
        trd_coeff_day = result[day][0]
        trd_temperatures, kernel_temperatures = estimate_temperatures(trd_coeff_day)
        trd_plot(trd_temperatures)
        print(trd_coeff_day)
    plt.show()



#figure_different_dtcs(airborne_dtc_iterative=False, ground_dtc=True)
#scatter_plots_after_different_dtc_corrections(ground_correction=False, airborne_single_correction=True,
 #                                             airborne_iterative_correction=False)

trd_figures_after_single_correction()