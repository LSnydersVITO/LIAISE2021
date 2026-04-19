import math
import matplotlib.pyplot as plt
from utils.other import remove_incomplete_field

# import numpy as np
import utils.arrays
from utils.folder_structure import get_field_data
from corrections.temporal_corrections.main import temporal_correct_multiple_days
from data_retrieval.general_variables.general_variables_fixed import *
from variables import *
from upscaling.variables_upscaling import RESOLUTION
from utils.arrays import *

import os


# matplotlib.use('Agg')

# def remove_incomplete_flights(field):
#     # List the number of non-empty observations for each day, each plane and each flight line
#
#     for day, day_dict in field.items():
#         for plane, plane_dict in day_dict.items():
#             number_of_observations = [0] * 7
#
#             for pixel_name, pixel_dict in plane_dict.items():
#                 for index, (observation_name, observation) in enumerate(pixel_dict.items()):
#                     if observation[BBT_STRING] != 0:
#                         number_of_observations[index] += 1
#
#             # Identify incomplete flights and remove the associated observations
#             indexes_less_than_5296 = [i for i, num in enumerate(number_of_observations) if num < 5000]
#             observations_to_remove = ['Observation ' + str(i + 1) for i in indexes_less_than_5296]
#             # Remove the incomplete observations from all pixels
#             for pixel_name, pixel_dict in plane_dict.items():
#                 for obs_name in observations_to_remove:
#                     if obs_name in pixel_dict:
#                         del pixel_dict[obs_name]
#
#     return field

def directional_effects_multiple_fields(fields):
    """
    Analyze directional effects on broadband brightness temperature (BBT) for multiple fields.

    Args:
        fields (list): A list containing field names.

    This function performs an analysis of directional effects on BBT for multiple fields. It calculates temperature
    deviations and angles for the fields, initializes figures for View Zenith Angle (VZA) and Sun Sensor Angle (SSA)
    analysis, and plots directional effects using the provided field data. The results are displayed in the figures.

    Returns:
        None
    """
    # Get the number of days from the DAYS_AND_PLANES dictionary
    number_of_days = len(DAYS_AND_PLANES.keys())

    # Initialize a figure for analyzing View Zenith Angle (VZA) effects
    fig_vza, axs_vza = init_dir_effect_figure(number_subfigures=number_of_days,
                                              directional_effect_label=f"{VIEW_ZENITH_ANGLE_STRING} [°]")

    # Initialize a figure for analyzing Sun Sensor Angle (SSA) effects
    fig_ssa, axs_ssa = init_dir_effect_figure(number_subfigures=number_of_days,
                                              directional_effect_label=f"sun sensor angle [°]")

    # Retrieve and process field data to create a dictionary of corrected fields
    fields_dictionary = temporal_corrected_fields_dictionary(fields)

    # Plot directional effects using the created dictionary and subplot axes
    plot_directional_effects(fields_dictionary, axs_vza, axs_ssa)

    return


def temporal_corrected_fields_dictionary(field_names):
    """
    Create a dictionary of corrected fields based on field names.

    Args:
        field_names (list): A list of field names to correct.

    Returns:
        dict: A dictionary of corrected fields with temperature deviations and angles.

    This function iterates through the uncorrected field names, retrieves and processes them to create a
    dictionary of corrected fields. It includes cropping, temperature deviation calculations, and
    angle information.
    """
    fields_dictionary = {}

    for field_name in field_names:
        # Define field_path
        field_folder_path = os.path.join(FOLDER_FIELDS_PATH, field_name)

        # Choose original field folder if resolution is 4m
        if RESOLUTION == 4:
            upscaled_field_folder_path = os.path.join(field_folder_path, BBT_STRING)

        # Else choose upscaled pixels based on defined resolution
        else:
            upscaled_field_folder_path = os.path.join(field_folder_path, "upscaled_BBT", f"{RESOLUTION}m")

        # Retrieve field data and metadata
        field, meta = get_field_data(upscaled_field_folder_path, DAYS_AND_PLANES)
        field = remove_incomplete_field(field)

        # Check if the field data is not empty
        if field[next(iter(field))][next(iter(field[next(iter(field))]))]:
            # Temporally correct the field
            crop_field_corrected, _, _, _ = temporal_correct_multiple_days(field, meta)

            # Calculate temperature deviations and angles
            data = field_temperature_deviations_and_angles(crop_field_corrected, bbt_deviation=True)

            # Add the corrected field data to the dictionary
            fields_dictionary[field_name] = data

    return fields_dictionary


def field_temperature_deviations_and_angles(field, bbt_deviation=True):
    """
    Calculate temperature deviations and angles for a given field.

    Args:
        field (dict): A dictionary containing field observations.
        bbt_deviation (bool, optional): Whether to calculate temperature deviations. Defaults to True.

    Returns:
        dict: A dictionary containing temperature deviations, view zenith angles, and sun-sensor angles for each day,
        plane and pixel.

    This function iterates through the field data and calculates temperature deviations, view zenith angles,
    and sun-sensor angles for each day, plane, pixel and observation.
    """
    temperatures_and_angles = {}
    for i, (day, day_dict) in enumerate(field.items()):
        temperatures_and_angles[day] = {}

        for plane, plane_dict in day_dict.items():
            temperatures_and_angles[day][plane] = {}

            for pixel_name, pixel_dict in plane_dict.items():
                temperatures_and_angles[day][plane][pixel_name] = {}
                plane_pixel_bbt, plane_pixel_vza, plane_pixel_ssa = [], [], []

                for observation in pixel_dict.values():
                    # Extract relevant observation values
                    pixel_observation_bbt = observation[BBT_STRING]
                    pixel_observation_vza = observation[VIEW_ZENITH_ANGLE_STRING]
                    pixel_observation_vaa = observation[VIEW_AZIMUTH_ANGLE_STRING]
                    pixel_observation_sza = observation[SOLAR_ZENITH_ANGLE_STRING]
                    pixel_observation_saa = observation[SOLAR_AZIMUTH_ANGLE_STRING]

                    # Calculate pixel_observation_sun_sensor_angle
                    if pixel_observation_vza is False:  # TODO check why this is necessary
                        pixel_observation_sun_sensor_angle = False
                    else:
                        pixel_observation_sun_sensor_angle = \
                            math.degrees(
                                math.acos(
                                    math.cos(math.radians(abs(pixel_observation_vza))) * math.cos(
                                        math.radians(abs(pixel_observation_sza)))
                                    + math.sin(math.radians(abs(pixel_observation_vza))) * math.sin(
                                        math.radians(abs(pixel_observation_sza)))
                                    * math.cos(math.radians(abs(pixel_observation_vaa - pixel_observation_saa)))
                                )
                            )

                    # Append values to the lists
                    plane_pixel_vza.append(pixel_observation_vza), plane_pixel_bbt.append(
                        pixel_observation_bbt), plane_pixel_ssa.append(pixel_observation_sun_sensor_angle)

                # Calculate temperature deviations if requested
                if bbt_deviation is True:
                    _, plane_pixel_bbt = remove_falses_from_lists(plane_pixel_vza, plane_pixel_bbt)
                    plane_pixel_vza, plane_pixel_ssa = remove_falses_from_lists(plane_pixel_vza, plane_pixel_ssa)

                    # Subtract the BBT value of the closest to NADIR observation from all values
                    plane_pixel_bbt -= plane_pixel_bbt[np.abs(plane_pixel_vza).argmin()]
                    # plane_bbt -= np.nanmedian(plane_bbt)

                temperatures_and_angles[day][plane][pixel_name] = \
                    {BBT_STRING: plane_pixel_bbt, VIEW_ZENITH_ANGLE_STRING: plane_pixel_vza,
                     "sun sensor angle": plane_pixel_ssa}

    print("Make sure that you converted the View azimuth angle to pixel's perspective!") # TODO adjust rest of code such that it still works (use utils.arrays.change_perspective_from_satellite_to_pixel(field))

    return temperatures_and_angles


# region FIGURE FUNCTIONS
def init_dir_effect_figure(number_subfigures, directional_effect_label):
    """
    Initialize a figure for analyzing directional effects.

    Args:
        number_subfigures (int): Number of subplots in the figure.
        directional_effect_label (str): Label for the directional effect being analyzed.

    Returns:
        tuple: A tuple containing the following:

        - fig (matplotlib.figure.Figure): The created figure.
        - axs (numpy.ndarray): An array of subplot axes.

    Initializes a figure with the specified number of subplots and sets labels for the x and y axes.
    """
    # Create subplots with shared x and y axes
    fig, axs = plt.subplots(nrows=number_subfigures, ncols=1, sharex="all", sharey="all", dpi=150)

    # Add a frameless subplot for labels
    fig.add_subplot(111, frameon=False)
    plt.tick_params(labelcolor='none', which='both', top=False, bottom=False, left=False, right=False)

    # Set x and y axis labels
    plt.xlabel(directional_effect_label)
    plt.ylabel(r'$\Delta$' + f"{BBT_STRING} [K]")

    return fig, axs


def plot_directional_effects(fields_dictionary, axs_vza, axs_ssa):
    """
    Create scatter plots and polynomial curves to analyze directional effects on broadband brightness temperature (BBT).

    Args:
        fields_dictionary (dict): A dictionary containing field data with temperature deviations and angles.
        axs_vza (numpy.ndarray): An array of subplot axes for View Zenith Angle (VZA) analysis.
        axs_ssa (numpy.ndarray): An array of subplot axes for Sun Sensor Angle (SSA) analysis.

    This function generates scatter plots and polynomial curves to investigate how directional effects, specifically
    VZA and SSA, influence broadband brightness temperature (BBT) deviations. It iterates through days and fields in
    the provided dictionary, creating scatter plots and fitting polynomial curves for each combination. Legends
    are added to the plots, and the figures are displayed.

    Returns:
        None
    """
    single_field = len(fields_dictionary.keys()) == 1
    single_field = False

    if single_field:
        axs_vza, axs_ssa = s_plot_directional_effects_single_field(fields_dictionary, axs_vza, axs_ssa)

    else:
        s_plot_directional_effects_multiple_fields(fields_dictionary, axs_vza, axs_ssa)

    # Create legends
    for ax in [axs_vza[1], axs_ssa[1]]:
        ax.legend()
        ax.legend(loc='center left', bbox_to_anchor=(1, 0.5))

    # Show the figures
    plt.show()

    return


def s_plot_directional_effects_single_field(fields_dictionary, axs_vza, axs_ssa):
    max_pixels_for_single_field = np.inf

    # Iterate through days
    for i, day in enumerate(DAYS_AND_PLANES):
        # vza_day, vza_day_no_hotspot, bbt_day, bbt_day_no_hotspot, ssa_day = [], [], [], [], []

        # Iterate through fields in the dictionary
        for field_name, field in fields_dictionary.items():
            vza_day_field, bbt_day_field, ssa_day_field = [], [], []
            legend_added = False
            for plane in field[day]:
                for pixel_number, (pixel_name, pixel) in enumerate(field[day][plane].items()):

                    if "Pixel" not in pixel_name:
                        pixel_name = f"Pixel {pixel_number + 1}"

                    if pixel_number < max_pixels_for_single_field:
                        # Extract data for the current day and field
                        vza_day_field.extend(pixel[VIEW_ZENITH_ANGLE_STRING])
                        bbt_day_field.extend(pixel[BBT_STRING])
                        ssa_day_field.extend(pixel["sun sensor angle"])

                        # number_of_colors = np.min([len(set(field[day][plane].keys())), max_pixels_for_single_field])
                        # colormap = plt.cm.get_cmap('tab20', number_of_colors)
                        vza_plane_pixel, ssa_plane_pixel, bbt_plane_pixel = remove_edging_effects(
                            pixel[VIEW_ZENITH_ANGLE_STRING],
                            pixel["sun sensor angle"],
                            pixel[BBT_STRING])

                        vza_plane_pixel_no_hotspot, bbt_plane_pixel_no_hotspot = remove_hotspot_effect(
                            vza_plane_pixel,
                            ssa_plane_pixel,
                            bbt_plane_pixel)

                        # if legend_added:
                        #     axs_vza[i].scatter(vza_plane_pixel_no_hotspot, bbt_plane_pixel_no_hotspot, marker='.',
                        #                        c=[colormap(pixel_number)])
                        #     axs_ssa[i].scatter(ssa_plane_pixel, bbt_plane_pixel, marker='.',
                        #                        c=[colormap(pixel_number)])
                        # else:
                        #     axs_vza[i].scatter(vza_plane_pixel_no_hotspot, bbt_plane_pixel_no_hotspot, marker='.',
                        #                        label=pixel_name, c=[colormap(pixel_number)])
                        #     axs_ssa[i].scatter(ssa_plane_pixel, bbt_plane_pixel, marker='.', label=pixel_name,
                        #                        c=[colormap(pixel_number)])

                legend_added = True

    return axs_vza, axs_ssa


def s_plot_directional_effects_multiple_fields(fields_dictionary, axs_vza, axs_ssa):
    for i, day in enumerate(DAYS_AND_PLANES):
        vza_day, vza_day_no_hotspot, bbt_day, bbt_day_no_hotspot, ssa_day = [], [], [], [], []

        # Iterate through fields in the dictionary
        for field_name, field in fields_dictionary.items():
            vza_day_field, bbt_day_field, ssa_day_field = [], [], []
            for plane in field[day]:
                for pixel_number, (pixel_name, pixel) in enumerate(field[day][plane].items()):
                    # Extract data for the current day and field
                    vza_day_field.extend(pixel[VIEW_ZENITH_ANGLE_STRING])
                    bbt_day_field.extend(pixel[BBT_STRING])
                    ssa_day_field.extend(pixel["sun sensor angle"])

            # Remove edging effects and hotspot effects
            vza_day_field, ssa_day_field, bbt_day_field = remove_edging_effects(vza_day_field, ssa_day_field,
                                                                                bbt_day_field)

            vza_day_field_no_hotspot, bbt_day_field_no_hotspot = remove_hotspot_effect(vza_day_field, ssa_day_field,
                                                                                       bbt_day_field)

            # Extend the lists for plotting
            vza_day.extend(vza_day_field)
            vza_day_no_hotspot.extend(vza_day_field_no_hotspot)
            bbt_day.extend(bbt_day_field)
            bbt_day_no_hotspot.extend(bbt_day_field_no_hotspot)
            ssa_day.extend(ssa_day_field)

            # Create scatter plots for View Zenith Angle (VZA)
            ax = axs_vza[i]
            # relative_bbt_day_field = bbt_day_field - np.nanmedian(bbt_day_field)

            # Determine scatter size based on resolution
            size_scatter = RESOLUTION ** 2 / 5000
            ax.scatter(vza_day_field_no_hotspot, bbt_day_field_no_hotspot, marker='.', label=field_name,
                       s=size_scatter)

            ax.set_xlim(-25, 25)
            ax.set_ylim(-4.5, 4)
            ax.set_title(day)
            ax.grid(True)

            ax = axs_ssa[i]
            ax.scatter(ssa_day_field, bbt_day_field, marker='.', label=field_name, s=size_scatter)

            ax.set_xlim(0, 60)
            ax.set_ylim(-4.5, 4)
            ax.set_title(day)
            ax.grid(True)

        # Remove NaNs from the data for fitting polynomial curves
        bbt_day_no_hotspot, vza_day_no_hotspot = utils.arrays.remove_nans_from_lists(bbt_day_no_hotspot,
                                                                                     vza_day_no_hotspot)
        bbt_day, ssa_day = utils.arrays.remove_nans_from_lists(bbt_day, ssa_day)

        # Fit and plot polynomial curves for VZA and SSA

        polynomial_trendline(vza_day_no_hotspot, bbt_day_no_hotspot, axs_vza[i], 2)
        exponential_decay_trendline(ssa_day, bbt_day, axs_ssa[i])
        # polynomial_trendline(ssa_day, bbt_day, axs_ssa[i], 3)
    return axs_vza, axs_ssa


def exponential_decay_trendline(x_values, y_values, ax):
    """Fit and plot an exponential decay trendline on the given axis. The numbers can be positive or negative."""
    import numpy as np
    from scipy.optimize import curve_fit

    # Fit an exponential decay function to the data
    def exp_decay(x, a, b, c):
        return a * np.exp(-b * x) + c

    # Convert to numpy arrays and remove NaNs/infs
    x_values = np.asarray(x_values)
    y_values = np.asarray(y_values)
    mask = np.isfinite(x_values) & np.isfinite(y_values)
    x_values = x_values[mask]
    y_values = y_values[mask]

    if len(x_values) < 3:
        # Not enough data to fit
        return

    # Initial guess for the parameters
    initial_guess = [1, 0.1, 0]

    try:
        # Fit the curve, increase maxfev to allow more iterations
        params, _ = curve_fit(exp_decay, x_values, y_values, p0=initial_guess, maxfev=5000)
        # Generate x values for plotting the trendline
        x_fit = np.linspace(0.01, max(x_values), 1000)
        y_fit = exp_decay(x_fit, *params)
        # Plot the trendline
        ax.plot(x_fit, y_fit, "r--")
    except Exception as e:
        print(f"Exponential fit failed: {e}")

    return


def polynomial_trendline(x_values, y_values, ax, polynomial_degree):
    """
    Fit and plot a polynomial trendline on the given axis.

    Args:
        x_values (array-like): X-axis values.
        y_values (array-like): Y-axis values.
        ax (matplotlib.axes._subplots.AxesSubplot): The axis where the trendline will be plotted.
        polynomial_degree (int): Degree of the polynomial to fit.

    This function fits a polynomial trendline of the specified degree to the given data and plots it on the provided
    axis.

    Returns:
        None
    """
    z = np.polyfit(x_values, y_values, polynomial_degree)
    p = np.poly1d(z)
    ax.plot(np.linspace(-50, 60, 1000), p(np.linspace(-50, 60, 1000)), "r--")
    return


# endregion

# region REMOVE EFFECTS

def remove_edging_effects(vza, ssa, bbt):
    """
    Remove edging effects from the input data based on view zenith angle (VZA).

    Args:
        vza (array-like): Array of view zenith angles in degrees.
        ssa (array-like): Array of sun-sensor angles in degrees.
        bbt (array-like): Array of broadband brightness temperatures.

    Returns:
        tuple: A tuple containing the following:

        - vza (array-like): View zenith angles with edging effects removed.
        - ssa (array-like): Sun-sensor angles with corresponding edging effects removed.
        - bbt (array-like): Broadband brightness temperatures with corresponding edging effects removed.

    Edging effects are removed by identifying VZA values less than -19 degrees as problematic and setting them to NaN.
    Additionally, any corresponding NaN values in the input arrays are removed to ensure data consistency.
    """
    # Convert vza to a NumPy array for manipulation
    vza = np.array(vza)

    # Set VZA values less than -19 degrees to NaN
    vza[vza < -19] = np.nan

    # Remove NaN values from vza and corresponding elements in bbt
    _, bbt = remove_nans_from_lists(list(vza), list(bbt))

    # Remove NaN values from vza and corresponding elements in ssa
    vza, ssa = remove_nans_from_lists(list(vza), list(ssa))

    return vza, ssa, bbt


def remove_hotspot_effect(vza, ssa, bbt):
    """
    Remove hotspot effects from the input data based on sun-sensor angle (SSA).

    Args:
        vza (array-like): Array of view zenith angles in degrees.
        ssa (array-like): Array of sun-sensor angles in degrees.
        bbt (array-like): Array of broadband brightness temperatures.

    Returns:
        tuple: A tuple containing the following:

        - vza (array-like): View zenith angles with hotspot effects removed.
        - bbt (array-like): Broadband brightness temperatures with corresponding hotspot effects removed.

    Hotspot effects are removed by identifying SSA values less than 15 degrees as problematic and setting them to NaN.
    Additionally, any corresponding NaN values in the input arrays are removed to ensure data consistency.
    """
    # Convert ssa to a NumPy array for manipulation
    ssa = np.array(ssa)

    # Set SSA values less than 15 degrees to NaN
    ssa[ssa < 15] = np.nan

    # Remove NaN values from ssa and corresponding elements in bbt
    _, bbt = remove_nans_from_lists(list(ssa), list(bbt))

    # Remove NaN values from ssa and corresponding elements in vza
    ssa, vza = remove_nans_from_lists(list(ssa), list(vza))

    return vza, bbt


# endregion

# region CODE EXECUTION
# Based on high to low LAI
# field_numbers = [1,5,6,7,10,11,12,13,17,19,21,22,25,28,30,31,32,33,34,36]
# field_numbers = [14,15,20]
# field_numbers = [2,3,4,8,9,16,18,23,24,25,26,27,29,35,37]

# Pure crop rows
# field_numbers = [30]
# field_numbers=[5,7]

# field_numbers = [2,3,4,16,18,29,26,35]
# field_numbers = [i + 1 for i in range(37)]
field_numbers = [1]

selected_fields = [f"field{field_number}" for field_number in field_numbers]
directional_effects_multiple_fields(selected_fields)

# endregion
