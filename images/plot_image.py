import matplotlib.pyplot as plt
import numpy as np
from data_retrieval.fields.fields_functions import extract_data
from utils.time import convert_metadata_dictionary_to_datetime_dictionary
from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import *


def show_image(image_array, title=""):
    minimum = np.nanpercentile(image_array, 0.5)
    maximum = np.nanpercentile(image_array, 99.5)

    _, ax = plt.subplots(figsize=(10, 8))
    plt.imshow(image_array, interpolation='nearest', vmin=minimum - 5, vmax=maximum + 5, cmap='OrRd')
    plt.axis('off')
    plt.tick_params(axis='both', which='both', length=0)

    cbar = plt.colorbar(aspect=5, shrink=0.5)
    cbar.set_label(title, fontsize=14)
    cbar.ax.tick_params(labelsize=12)


def plot_3d_polar_surface(crop_field, day=None, plane=None):
    """
    Creates a polar plot showing the observation angles and the observed land surface temperature (LST)

    Parameters:
    - crop_field (dict): A dictionary containing the LST observations at different positions. The keys of the dictionary
      represent the position (in UTM coordinates), and the values represent a dictionary of seven observations, each
      containing the following information:
        - x: easting
        - y: northing
        - Temperature: Observed LST
        - View zenith angle: angle between the observer and the observed surface in the zenith direction
        - View azimuth angle: angle between the observer and the observed surface in the azimuth direction
        - Solar zenith angle: angle between the sun and the observed surface in the zenith direction
        - Solar azimuth angle: angle between the sun and the observed surface in the azimuth direction

    Returns:
    - fig (matplotlib.figure.Figure): The generated figure object.
    """
    # Extract necessary data from crop_field
    zenith_angles, azimuth_angles, observed_lst, solar_zenith_angles, solar_azimuth_angles, observation_numbers = \
        extract_data(crop_field)

    # Convert theta and r values to radians for use in polar plot
    theta = np.radians(azimuth_angles)
    r = np.radians(zenith_angles)

    # Convert solar azimuth and zenith angles to radians for use in polar plot
    theta_sun = np.radians(solar_azimuth_angles)
    r_sun = np.radians(solar_zenith_angles)

    # Create polar plot
    fig, ax = plt.subplots(subplot_kw={'projection': 'polar'})

    # Plot the observed data points in blue
    sc = ax.scatter(theta, r, c='blue', s=1, label='Sensor\'s position relative to pixel')

    # Plot the solar data points in red
    sc_sun = ax.scatter(theta_sun, r_sun, c='red', s=30, label='Sun\'s position')

    # Add observation numbers as labels next to the corresponding data points
    handles = [sc, sc_sun]  # List of handles (artists) for the legend
    labels = ['Sensor\'s position relative to pixel', 'Sun\'s position']  # List of labels for the legend
    labeled_obs_numbers = set()  # Initialize set to keep track of labeled observation numbers

    for i, obs_num in enumerate(observation_numbers):
        if obs_num not in labeled_obs_numbers:  # Check if observation number has not been labeled already
            labeled_obs_numbers.add(obs_num)  # Add observation number to set of labeled numbers

            # Add text label for the observation number near the corresponding data point
            sensor_zenith, sensor_azimuth = 0, 0
            j = 0
            # Avoid setting the sensor angles to a "death" pixel.
            while sensor_zenith == 0:
                sensor_zenith = r[i + j * max(observation_numbers)]
                sensor_azimuth = theta[i + j * max(observation_numbers)]
                j += 1

                if i + j * max(observation_numbers) + 1 > len(r):
                    sensor_zenith = None

            if sensor_zenith is None:
                pass

            # ax.text(sensor_azimuth+(np.radians(6)/(sensor_zenith/np.radians(40))), sensor_zenith+np.radians(0),
            # str(obs_num), ha='right', va='bottom', color='blue', label='Observation #')
            else:
                ax.annotate(str(obs_num), xy=[sensor_azimuth + np.radians(1), sensor_zenith + np.radians(1)],
                            color='blue', label='Observation #', fontsize=12)
                ax.text(theta_sun[i] - np.radians(0), r_sun[i] + np.radians(4), str(obs_num), ha='right', va='bottom',
                        color='red', label='Observation #')

    # Add a fake scatter plot with a single point to represent the label for the observation numbers
    handles.append(ax.scatter([], [], marker="$1$", color='blue'))
    handles.append(ax.scatter([], [], marker="$1$", color='red'))

    labels.append('Observation 1')
    labels.append('Observation 1')

    # Set polar plot properties
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    # ax.set_rmax(np.radians(int(max(zenith_angles) + 3)))
    ax.set_rmax(np.radians(int(23)))
    ax.set_rticks(np.radians(range(0, 24, 5)))
    # ax.set_rticks(np.radians(range(0, int(max(zenith_angles) + 1), 5)))
    ax.set_yticklabels(np.round(np.degrees(ax.get_yticks()), 2))

    # Set title
    plt.title(f"{day}: {plane}")

    # Display the plot
    plt.tight_layout()

    # Adjust layout and position of legend
    legend = ax.legend(handles=handles, labels=labels, loc='lower center', ncol=2, bbox_to_anchor=(0.5, -0.3))
    ax.add_artist(legend)

    # Adjust subplot layout to make space for the legend
    plt.subplots_adjust(bottom=0.2)  #

    # Display the plot
    plt.show(block=False)

    return fig


# def create_boxplots_alternative_revise(crop_field, metadata_dictionary, boxplot_figure=True,
#                                        directional_correction=None,
#                                        crop_field_uncorrected=None, p95_interval=None):
#     """
#     Create box plots to visualize the distribution of temperature observations for each observation in the crop field.
#
#     Parameters: - crop_field (dict): a dictionary containing the temperature observations at different coordinates.
#     The structure of the dictionary should be {coordinates: {observation_1: {'Temperature': value}, observation_2: {
#     'Temperature': value}, ..., observation_7: {'Temperature': value}}} - metadata_dictionary: a dictionary
#     containing metadata for each observation. Returns: - observed_mean_temperature (list): A list of the mean
#     temperatures for each of the seven observations.
#     """
#
#     def get_mean_values(field):
#         """
#         Calculate mean and median temperature and mean view zenith angle for each observation in the crop field.
#         Parameters: - crop_field (dict): a dictionary containing the temperature observations at different
#         coordinates. Returns: - tuple: a tuple of four lists containing the mean temperature, median temperature,
#         mean view zenith angle, and mean absolute view zenith angle for each of the seven observations.
#         """
#         # Create empty nested list with 7 lists inside to store observed data and view zenith angle
#         observed_temperature = [[] for _ in range(7)]
#         view_zenith = [[] for _ in range(7)]
#
#         # Iterate through crop_field dictionary
#         for key_coordinates in field:
#             i = 0  # Initialize counter
#             # Iterate through observations for each coordinate
#             for pixel_observation in field[key_coordinates]:
#                 # Check if Temperature value is not 0
#                 if field[key_coordinates][pixel_observation][LST_STRING] != 0:
#                     # Append Temperature and View zenith angle to corresponding nested lists
#                     observed_temperature[i].append(field[key_coordinates][pixel_observation][LST_STRING])
#                     view_zenith[i].append(field[key_coordinates][pixel_observation][VIEW_ZENITH_ANGLE_STRING])
#                 i += 1  # Increment counter to move on to the next observation
#
#         # Calculate mean and median Temperature and mean View zenith angle for each observation
#         observed_mean_lst = [np.mean(observed_temperature[i]) for i in range(7)]
#         # observed_median_temperature = [np.median(observed_lst[i]) for i in range(7)]
#         vza_mean = [np.mean(view_zenith[i]) for i in range(7)]
#         vza_abs_mean = [np.mean(np.abs(view_zenith[i])) for i in range(7)]
#
#         return observed_temperature, observed_mean_lst, vza_mean, vza_abs_mean
#
#     # Convert metadata dictionary to datetime dictionary
#     time_dictionary = convert_metadata_dictionary_to_datetime_dictionary(metadata_dictionary=metadata_dictionary,
#                                                                          hours_and_minutes_format=True)
#
#     # Get mean temperature and view zenith angle for each observation
#     observed_lst, observed_mean_temperature, view_zenith_mean, view_zenith_abs_mean = get_mean_values(crop_field)
#     # data,_,_ = get_mean_field_values_single_plane(crop_field) observed_mean_temperature, view_zenith_mean,
#     # view_zenith_abs_mean = data[LST_STRING], data[VIEW_ZENITH_ANGLE_STRING], data[f"mean absolute {
#     # VIEW_ZENITH_ANGLE_STRING}"]
#
#     # observed_lst = [ [], [] ... [] ] # list with 7 lists (one for each observation)
#     # put
#
#     # Sort observations by mean view zenith angle
#     observed_lst_sorted, view_zenith_abs_mean_sorted, observation_numbers_string, indices_order = sort_observations(
#         observed_lst,
#         view_zenith_mean,
#         view_zenith_abs_mean,
#         time_dictionary)
#     if crop_field_uncorrected is not None:
#         observed_lst_uncorrected, observed_mean_temperature_uncorrected, view_zenith_mean, view_zenith_abs_mean = \
#             get_mean_field_values_single_plane(
#                 crop_field_uncorrected)
#         observed_lst_sorted_uncorrected, view_zenith_abs_mean_sorted, observation_numbers_string, indices_order = \
#             sort_observations(
#                 observed_lst_uncorrected,
#                 view_zenith_mean,
#                 view_zenith_abs_mean,
#                 time_dictionary)
#         multi_temperature_observation_plot([observed_lst_sorted_uncorrected, observed_lst_sorted],
#                                            view_zenith_abs_mean_sorted, observation_numbers_string)
#
#     if directional_correction is None:
#         # Generate temperature observation plot
#         fig = temperature_observation_plot(observed_lst_sorted, view_zenith_abs_mean_sorted,
#         observation_numbers_string,
#                                            boxplot_figure=boxplot_figure)
#
#     else:
#         u_bound = []
#         l_bound = []
#         directional_corrected_lst = []
#         directional_corrected_mean_temperature = []
#         index_correction = 0
#         for observation in range(len(observed_lst)):
#             if np.isnan(observed_mean_temperature[observation]):
#                 directional_corrected_lst.append(np.nan)
#                 directional_corrected_mean_temperature.append(np.nan)
#                 #
#                 u_bound.append(np.nan)
#                 l_bound.append(np.nan)
#                 #
#                 index_correction += 1
#             else:
#
#                 directional_corrected_lst.append(
#                     observed_lst_sorted[observation] - directional_correction[observation - index_correction])
#                 directional_corrected_mean_temperature.append(
#                     observed_mean_temperature[observation] - directional_correction[observation - index_correction])
#
#                 #
#                 u_bound.append(np.array(directional_correction[observation - index_correction]) - np.array(
#                     p95_interval[observation - index_correction][0]))
#                 l_bound.append(np.array(p95_interval[observation - index_correction][1]) - np.array(
#                     directional_correction[observation - index_correction]))
#                 #
#
#         directional_corrected_lst_sorted, view_zenith_abs_mean_sorted, observation_numbers_string, indices_order = \
#             sort_observations(
#                 directional_corrected_lst,
#                 view_zenith_mean,
#                 view_zenith_abs_mean,
#                 time_dictionary)
#         if p95_interval:  # TODO: check if right sorted
#             #             for t in range(len(directional_corrected_mean_temperature)):
#             # #                if np.isnan(directional_corrected_mean_temperature[t]):
#             # #                    u_bound.append(np.nan)
#             # #                    l_bound.append(np.nan)
#             # #                    index_correction += 1
#             # #                else:
#             #                 u_bound.append(np.array(directional_correction[t]) - np.array(p95_interval[t][0]))
#             #                 l_bound.append(np.array(p95_interval[t][1]) - np.array(directional_correction[t]))
#
#             # for t in range(len(directional_correction)):
#             #    u_bound.append(np.array(directional_correction[t]) - np.array(p95_interval[t][0]))
#             #    l_bound.append(np.array(p95_interval[t][1]) - np.array(directional_correction[t]))
#
#             indices_order = [view_zenith_abs_mean.index(i) for i in view_zenith_abs_mean_sorted]
#             u_bound_sorted = [u_bound[i] for i in indices_order[:len(u_bound)]]
#             l_bound_sorted = [l_bound[i] for i in indices_order[:len(l_bound)]]
#             p95_interval_sorted = [l_bound_sorted, u_bound_sorted]
#
#         else:
#             p95_interval_sorted = False
#
#         if len(directional_corrected_lst_sorted) != len(p95_interval_sorted[0]):
#             for i in range(len(directional_corrected_lst_sorted)):
#                 print(directional_corrected_lst_sorted[i])
#                 if i >= len(p95_interval_sorted[0]):
#                     p95_interval_sorted[0].append(np.nan)
#                     p95_interval_sorted[1].append(np.nan)
#                 elif directional_corrected_lst_sorted[i] is np.nan:
#                     p95_interval_sorted[0].insert(i, np.nan)
#                     p95_interval_sorted[1].insert(i, np.nan)
#
#         fig = multi_temperature_observation_plot([observed_lst_sorted, directional_corrected_lst_sorted],
#                                                  view_zenith_abs_mean_sorted, observation_numbers_string,
#                                                  p95_interval=p95_interval_sorted)
#
#     return fig


def multi_temperature_observation_plot(observed_lst_sorted_list, view_zenith_abs_mean_sorted,
                                       observation_numbers_string, p95_interval=None):
    """
    Generates a plot that shows observed temperatures and their corresponding view zenith angle (VZA) mean, sorted by
    observation number.
    Parameters:
    observed_lst_sorted (list): A list of seven sub-lists. Each sub-list contains observed temperatures for a given
    observation number.
    view_zenith_abs_mean_sorted (list): A list of seven view zenith angle means, sorted by observation number.
    observation_numbers_string (list): A list of seven strings, each containing the observation number.

    Returns:None
    """

    fig, ax1 = plt.subplots(figsize=(11, 6))
    # colors = plt.rcParams['axes.prop_cycle'].by_key()['color']

    for i, observed_lst_sorted in enumerate(observed_lst_sorted_list):
        # color = colors[i % len(colors)]  # Cycle through colors if there are more sets than colors
        linestyle = "--" if i == 0 else "-"
        lw = 1 if i == 0 else 4
        color = 'k' if i == 0 else 'tab:blue'
        label = 'LST$_{mean}$' if i == 0 else 'directionally corrected LST$_{mean}$'

        # Calculate mean and standard deviation of the data
        means = [np.mean(observed_lst) for observed_lst in observed_lst_sorted]
        stds = [np.std(observed_lst) for observed_lst in observed_lst_sorted]
        # Create bar plot with error bars
        # ax1.errorbar(np.arange(len(observation_numbers_string)), means[:len(observation_numbers_string)],
        # yerr=stds[:len(observation_numbers_string)],lw=lw,ls= linestyle , capsize=10,label= label, color=color,
        # marker='+')

        if i == 0:
            ax1.plot(np.arange(len(observation_numbers_string)), means[:len(observation_numbers_string)], lw=lw,
                     ls=linestyle, label=label, color=color, marker='+')

            # ax1.errorbar(-.5, means[int(len(means)/2)], yerr=stds[0], fmt='none',color='k', capsize=5, label='Field
            # variability central flight (1$\sigma$)',lw=2)
            # ax1.errorbar(-.3, means[int(len(means)/2)], yerr = 1,
            # fmt='none', capsize=5, color='r', label='LSTM target accuracy', lw=2)

        if i == 1 and p95_interval is None:
            lw = 4
            # color = 'orange'
            label = 'temporally corrected LST$_{mean}$'

            ax1.plot(np.arange(len(observation_numbers_string)), means[:len(observation_numbers_string)],
                     lw=lw, ls=linestyle, label=label,
                     marker='+', markersize=15)

        if i == 1 and p95_interval:
            lw = 4
            # color = 'orange'
            label = 'directionally corrected LST$_{mean}$ (95% CI)'

            if len(p95_interval[0]) != len(observation_numbers_string):
                p95_interval[0] = [x for x in p95_interval[0] if not np.isnan(x)]
                p95_interval[1] = [x for x in p95_interval[1] if not np.isnan(x)]

            ax1.errorbar(np.arange(len(observation_numbers_string)), means[:len(observation_numbers_string)],
                         yerr=(p95_interval[0], p95_interval[1]), lw=lw, ls=linestyle, capsize=10, label=label,
                         marker='+', markersize=15)

            ax1.errorbar(-.5, means[int(len(means) / 2)], yerr=stds[3], fmt='none', color='k', capsize=5,
                         label=r'Field variability central flight (1$\sigma$)', lw=2)
            ax1.errorbar(-.3, means[int(len(means) / 2)], yerr=1, fmt='none', capsize=5, color='r',
                         label='LSTM target accuracy', lw=2)

        # Set x-tick labels and axis labels
        # ax1.set_xticks(np.arange(len(means)))
        ax1.set_xticks(np.arange(len(observation_numbers_string)))
        ax1.set_xticklabels([observation_numbers_string[i] for i in range(len(observation_numbers_string))])
        # ax1.set_ylim([min(means)-max(stds), max(means)+1.2*max(stds)])

    # Change the order of the legend items
    handles, labels = ax1.get_legend_handles_labels()
    if len(handles) == 4:
        handles = [handles[0], handles[3], handles[1], handles[2]]  # swap the order of the handles
        labels = [labels[0], labels[3], labels[1], labels[2]]  # swap the order of the labels

    # Add legend
    if handles:
        ax1.legend(handles, labels, loc='upper right', ncol=1, fontsize=16.85,
                   bbox_to_anchor=(1.85, 0.9))  # , bbox_to_anchor=(1.3, 0.9)

    # ax1.set_title('Observed LST Boxplot')
    ax1.set_ylabel('LST [K]', fontsize=16.85)
    ax1.set_xlabel('Observation', fontsize=16.85)
    ax1.tick_params(axis='both', labelsize=16.85)

    # Create a second x-axis on top of the first one
    ax1.set_ylim([303, 309])
    ax2 = ax1.twiny()

    # Set the range and ticks for the second x-axis
    ax2.set_xlim(ax1.get_xlim())
    ax2.set_xticks(ax1.get_xticks())
    nan_mask = np.isnan(view_zenith_abs_mean_sorted)
    # ax2.set_xticklabels([str(round(view_zenith_abs_mean_sorted[i])) + "°" for i in range(7) if not nan_mask[i]])

    tick_labels = []
    for i in range(len(observation_numbers_string)):
        if not nan_mask[i]:
            tick_labels.append(str(round(view_zenith_abs_mean_sorted[i])) + "°")
        else:
            tick_labels.append("")  # Add an empty label for the missing value
    ax2.set_xticklabels(tick_labels)

    ax2.set_xlabel('Mean VZA of observation', fontsize=16.85)
    ax2.tick_params(axis='both', labelsize=16.85)

    # Adjust the position of the second x-axis to match the first one
    ax2.spines["bottom"].set_position(("axes", 0))
    ax2.tick_params(axis='x', pad=0)
    plt.show(block=False)
    return fig


def sort_observations(observed_lst, angle, angle_abs, time_dictionary):
    """
    Sort the observations based on the mean view zenith angle, and handle any NaN values in the angle list.

    Parameters:

    angle (list): a list of mean view zenith angles for each observation.
    observed_lst (list): a list of nested lists containing observed temperature values for each observation at each
    coordinate.
    time_dictionary (dict): a dictionary containing the time information for each observation.
    Returns:

    observed_lst_sorted (list): a sorted list of nested lists containing observed temperature values for each
     observation at each coordinate based on ascending or descending mean view zenith angle.
    view_zenith_abs_mean_sorted (list): a sorted list of absolute mean view zenith angles for each observation based on
    ascending or descending mean view zenith angle.
    observation_numbers_string (list): a list of observation numbers in string format with their corresponding time
    information for plotting, based on ascending or descending mean view zenith angle.
    """

    # Check for NaN values in the mean view zenith angle and update the observation numbers accordingly
    nan_indices = [i for i in range(len(angle)) if np.isnan(angle[i])]
    view_zenith_mean_no_nan = [v for v in angle if not np.isnan(v)]

    observation_numbers_no_nan = [i + 1 for i in np.argsort(view_zenith_mean_no_nan
                                                            )[::-1]]
    print(nan_indices)
    print(view_zenith_mean_no_nan)
    print(observation_numbers_no_nan)
    # TODO Observation_numbers_no_nan not well defined!!!
    real_observations = len(time_dictionary.keys())

    for index in nan_indices:
        observations_no_nan_update = []
        for i in observation_numbers_no_nan:
            if i > index:
                i += 1
            observations_no_nan_update.append(i)
        observation_numbers_no_nan = observations_no_nan_update
    print(observation_numbers_no_nan)

    # Create a list of observation numbers in string format for plotting based on descending or ascending
    # view zenith angle
    # angle_no_nan = [element for element in angle if not np.isnan(element)]
    if np.mean(observation_numbers_no_nan[-3:]) > np.mean(observation_numbers_no_nan[:3]):
        no_reverse = True

    else:
        no_reverse = False
        observation_numbers_no_nan.reverse()

    for index in nan_indices:
        observation_numbers_no_nan.insert(index, index + 1)
    observation_numbers = observation_numbers_no_nan
    observation_numbers = observation_numbers[0:real_observations]
    print(observation_numbers)

    # if no_reverse is False:
    #    observation_numbers_string = [f"{number}| {time_dictionary['Observation '+str(number)]}" for number in
    #    observation_numbers[::-1]]

    # else:
    observation_numbers_string = [f"{number}| {time_dictionary['Observation ' + str(number)]}" for number in
                                  observation_numbers]

    # Sort observed_lst and view_zenith_mean lists based on descending or ascending mean view zenith angle and
    # create sorted lists
    observed_lst_sorted, view_zenith_mean_sorted = zip(
        *sorted(zip(observed_lst, angle), key=lambda x: x[1], reverse=no_reverse))
    view_zenith_abs_mean_sorted, view_zenith_mean_sorted = zip(
        *sorted(zip(angle_abs, angle), key=lambda x: x[1], reverse=no_reverse))

    indices_order = [angle_abs.index(i) for i in view_zenith_abs_mean_sorted]
    if no_reverse is False:
        indices_order.reverse()

    print(observation_numbers_string)
    print(indices_order)
    return observed_lst_sorted, view_zenith_abs_mean_sorted, observation_numbers_string, indices_order


def create_boxplots(crop_field, metadata_dictionary, boxplot_figure=True):
    """
    Create boxplots or bar plots for temperature observations with optional standard deviation display.

    Args:
        crop_field (dict): Dictionary containing temperature observations at different coordinates.
        metadata_dictionary (dict): Dictionary containing metadata for observations.
        boxplot_figure (bool): If True, create boxplots. If False, create bar plots with standard deviation.

    Returns:
        matplotlib.figure.Figure: The generated figure.
    """

    def get_mean_values(field):
        """
        Calculate mean and median temperature and mean view zenith angle for each observation in the crop field.

        Parameters:
            field (dict): A dictionary containing the temperature observations at different coordinates.

        Returns:
            tuple: A tuple of four lists containing the observed temperature, mean temperature, mean view zenith angle,
                   and mean absolute view zenith angle for each of the seven observations.
        """

        # Create empty nested list with 7 lists inside to store observed data and view zenith angle
        observed_temperature = [[] for _ in range(7)]
        view_zenith = [[] for _ in range(7)]

        # Iterate through crop_field dictionary
        for key_coordinates in field:
            i = 0  # Initialize counter
            # Iterate through observations for each coordinate
            for pixel_observation in field[key_coordinates]:
                # Check if Temperature value is not 0
                if field[key_coordinates][pixel_observation][LST_STRING] != 0:
                    # Append Temperature and View zenith angle to corresponding nested lists
                    observed_temperature[i].append(field[key_coordinates][pixel_observation][LST_STRING])
                    view_zenith[i].append(field[key_coordinates][pixel_observation][VIEW_ZENITH_ANGLE_STRING])
                i += 1  # Increment counter to move on to the next observation

        # Calculate mean and median Temperature and mean View zenith angle for each observation
        observed_mean_lst = [np.mean(observed_temperature[i]) for i in range(7)]
        # observed_median_temperature = [np.median(observed_lst[i]) for i in range(7)]
        vza_mean = [np.mean(view_zenith[i]) for i in range(7)]
        vza_abs_mean = [np.mean(np.abs(view_zenith[i])) for i in range(7)]

        return observed_temperature, observed_mean_lst, vza_mean, vza_abs_mean

    # Convert metadata dictionary to datetime dictionary
    time_dictionary = convert_metadata_dictionary_to_datetime_dictionary(metadata_dictionary=metadata_dictionary,
                                                                         hours_and_minutes_format=True)

    # Get mean temperature and view zenith angle for each observation
    observed_lst, observed_mean_temperature, view_zenith_mean, view_zenith_abs_mean = get_mean_values(crop_field)

    # Sort observations by mean view zenith angle
    observed_lst_sorted, view_zenith_abs_mean_sorted, observation_numbers_string, indices_order = \
        sort_observations(observed_lst, view_zenith_mean, view_zenith_abs_mean, time_dictionary)

    fig, ax1 = plt.subplots()

    if boxplot_figure:
        # Create box plot on ax1
        if len(observation_numbers_string) != len(observed_lst_sorted):
            for additional_observation in range(len(observed_lst_sorted) - len(observation_numbers_string)):
                observation_numbers_string.append("")

        ax1.boxplot(observed_lst_sorted, labels=[observation_numbers_string[i] for i in range(
            len(observation_numbers_string))], whis=10, showmeans=True, meanprops={'marker': '+',
                                                                                   "markeredgecolor": "black"})

    else:
        ax1 = get_standard_deviation_instead_of_boxplot(ax1, observed_lst_sorted, observation_numbers_string)

    fig = setup_temperature_observation_plot(fig, ax1, view_zenith_abs_mean_sorted, observation_numbers_string)

    return fig


def get_standard_deviation_instead_of_boxplot(ax1, observed_lst_sorted, observation_numbers_string):
    """
    Create a bar plot with error bars showing mean and standard deviation.

    Args:
        ax1 (matplotlib.axes._subplots.AxesSubplot): The axis for the plot.
        observed_lst_sorted (list of numpy.ndarray): List of arrays containing observed data.
        observation_numbers_string (list): List of observation numbers as strings.

    Returns:
        matplotlib.axes._subplots.AxesSubplot: The configured axis.
    """

    # Calculate mean and standard deviation of the data for each observation
    means = [np.mean(observed_lst_sorted_list) for observed_lst_sorted_list in observed_lst_sorted]
    stds = [np.std(observed_lst_sorted_list) for observed_lst_sorted_list in observed_lst_sorted]

    # Create bar plot with error bars
    ax1.errorbar(np.arange(len(observation_numbers_string)), means[:len(observation_numbers_string)],
                 yerr=stds[:len(observation_numbers_string)], capsize=5, label=r'1 $\sigma$ interval')

    # Set x-tick labels and axis labels
    ax1.set_xticks(np.arange(len(observation_numbers_string)))
    ax1.set_xticklabels([observation_numbers_string[i] for i in range(len(observation_numbers_string))])

    # Add legend
    ax1.legend(loc='upper center', bbox_to_anchor=(1.2, 0.9), ncol=2)

    # Return the configured axis
    return ax1


def setup_temperature_observation_plot(fig, ax1, view_zenith_abs_mean_sorted, observation_numbers_string):
    """
    Set up a temperature observation plot with a twinned x-axis showing mean viewing zenith angles.

    Args:
        fig (matplotlib.figure.Figure): The figure to use for the plot.
        ax1 (matplotlib.axes._subplots.AxesSubplot): The primary axis for the plot.
        view_zenith_abs_mean_sorted (numpy.ndarray): Array of mean viewing zenith angles.
        observation_numbers_string (list): List of observation numbers as strings.

    Returns:
        matplotlib.figure.Figure: The configured figure.
    """

    # Set labels for the primary x and y axes
    ax1.set_ylabel('Temperature [K]')
    ax1.set_xlabel('Observation')

    # Create a second x-axis on top of the first one
    ax2 = ax1.twiny()

    # Set the range and ticks for the second x-axis to match the primary x-axis
    ax2.set_xlim(ax1.get_xlim())
    ax2.set_xticks(ax1.get_xticks())

    # Handle NaN values in view_zenith_abs_mean_sorted
    nan_mask = np.isnan(view_zenith_abs_mean_sorted)

    # Generate tick labels for the second x-axis
    tick_labels = []
    for i in range(len(observation_numbers_string)):
        if not nan_mask[i]:
            tick_labels.append(str(round(view_zenith_abs_mean_sorted[i])) + "°")
        else:
            tick_labels.append("")  # Empty label for NaN values
    ax2.set_xticklabels(tick_labels)

    # Set label for the second x-axis
    ax2.set_xlabel('Mean VZA of observation')

    # Adjust the position of the second x-axis to align with the primary x-axis
    ax2.spines["bottom"].set_position(("axes", 0))

    # Set padding for tick labels on the second x-axis
    ax2.tick_params(axis='x', pad=0)

    # Return the configured figure
    return fig
