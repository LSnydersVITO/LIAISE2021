from shapely.geometry import Point
from matplotlib.ticker import FuncFormatter

from images import plot_image

import matplotlib.pyplot as plt
import numpy as np
from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import *
from images.figure_variables import *
import matplotlib.ticker as tick
from corrections.temporal_corrections.dtc.airborne import get_flight_times_and_temperatures
import matplotlib

matplotlib.use('TkAgg')


def show_ftp_dictionary_images(dictionary, lst=True, view_zenith=False, view_azimuth=False):
    for filename in dictionary:
        if lst:
            plot_image.show_image(dictionary[filename][LST_STRING], title=LST_STRING)

        if view_zenith:
            plot_image.show_image(dictionary[filename][VIEW_ZENITH_ANGLE_STRING], title=VIEW_ZENITH_ANGLE_STRING)

        if view_azimuth:
            plot_image.show_image(dictionary[filename][VIEW_AZIMUTH_ANGLE_STRING], title=VIEW_AZIMUTH_ANGLE_STRING)
    plt.show()
    return


def show_single_field(crop_field, plane=None, day=None, observation=None, emissivity=False, average_LST=False,
                      polygons=None, value_range=None):  # TODO: refine
    """
    Display a temperature heatmap for a single crop field or observation.

    This function takes a crop field dictionary, along with optional parameters for plane, day,
    and observation, and generates a temperature heatmap based on the data. The heatmap is plotted
    using matplotlib.

    Parameters:
        crop_field (dict): A dictionary representing the crop field data. It should have the
                           following format:
                           {
                               (east_coordinate, north_coordinate): {
                                   observation_id_1: {LST_STRING: temperature_value_1},
                                   observation_id_2: {LST_STRING: temperature_value_2},
                                   ...
                               },
                               ...
                           }

        plane (optional): The plane for which the heatmap is to be displayed. If provided, only
                          data for that specific plane will be used.

        day (optional): The day for which the heatmap is to be displayed. If provided, only data
                        for that specific day will be used.

        observation (optional): The observation ID for which the heatmap is to be displayed. If
                                provided, only data for that specific observation will be used.

        average_LST (optional): If True, the function will calculate and display the average
                               temperature (LST) for multiple observations at the same position.
                               Default is False.

        emissivity (optional): If True, the emissivity is shown instead of LST. Default is False.

        polygons (optional): A list of Polygon objects to be plotted on the heatmap. Each
                             polygon should be defined as a sequence of coordinates.

        value_range (optional): A list with two elements (min_value, max_value) with the figure range

    Note:
        If both 'day' and 'plane' are provided, the function will extract data for the specified
        'day' and 'plane'. If only 'plane' is provided, it will extract data for the specified
        'plane' for all available days. If only 'day' is provided, it will extract data for the
        specified 'day' across all available planes.

    Returns:
        fig: The figure will be returned.
    """
    temperature_string = BBT_STRING if BBT_INSTEAD_OF_LST else LST_STRING
    crop_field = crop_field.get(day, {}).get(plane, crop_field)

    positions_list = list(crop_field.keys())
    north_coordinates = [coordinate[1] for coordinate in positions_list]
    east_coordinates = [coordinate[0] for coordinate in positions_list]
    north_ref = min(north_coordinates)
    east_ref = min(east_coordinates)

    rows = int((max(north_coordinates) - north_ref) / 4 + 1)
    columns = int((max(east_coordinates) - east_ref) / 4 + 1)

    lst_array = np.zeros((columns, rows))

    for position in positions_list:
        row = int((position[1] - north_ref) / 4)
        column = int((position[0] - east_ref) / 4)

        if observation is not None:
            lst_array[column][row] = crop_field[position][observation][temperature_string]

        elif average_LST:
            lst_observations = [crop_field[position][observation][temperature_string]
                                for observation in crop_field[position]
                                if crop_field[position][observation][temperature_string] != 0]
            lst_array[column][row] = np.mean(lst_observations)

        else:
            lst_array[column][row] = crop_field[position]["Observation 1"][temperature_string]

    lst_array = np.rot90(lst_array)
    range_temperature = lst_array[lst_array != 0]

    fig, ax = plt.subplots()

    figure_title = False
    if value_range:
        vmin, vmax = value_range[0], value_range[1]

    elif not np.any(range_temperature):
        vmin, vmax = 0, 1
        figure_title = "No observations for this plane"

    else:
        vmin, vmax = np.percentile(range_temperature, [0, 100])

    im = ax.imshow(lst_array, vmin=vmin, vmax=vmax)
    cbar3 = fig.colorbar(im, aspect=2.5)

    if figure_title:
        ax.set_title(figure_title)
    elif emissivity:
        cbar3.set_label("[/]")
        ax.set_title("Broadband Emissivity")
    else:
        cbar3.set_label("K")
        ax.set_title("Temperature")

    # Add polygons to the figure if provided
    if polygons:
        # Use the provided Polygon objects directly
        for polygon in polygons:
            # Extract the exterior coordinates of the polygon
            x, y = polygon.exterior.xy

            # Adjust the coordinates to match the heatmap's scale and units
            x = [((coord - east_ref) / 4) for coord in x]
            y = [rows - 1 - ((coord - north_ref) / 4) for coord in y]

            # Plot the exterior in red (adjust color as needed)
            ax.plot(x, y, color='red', linewidth=0.5)

    return fig


def trd_plot(temperatures):
    if TRD_RELATIVE_TEMPERATURES:  # make nadir temperature 0
        f_nadir = temperatures[0][0]
        temperatures = temperatures - f_nadir

    # Remove first row of temperatures because all the values are the same (zenith angle = 0)
    temperatures = temperatures[1:]

    theta = np.linspace(1, len(temperatures), len(temperatures))
    phi = np.radians(np.linspace(0, 360, 361))

    # minimum_cbar = False
    if not MINIMUM_CBAR or np.isnan(MINIMUM_CBAR):
        minimum_cbar = np.nanpercentile(temperatures, 1) - 0.1 * (
                np.nanmean(temperatures) - np.nanpercentile(temperatures, 1))
        maximum_cbar = np.nanmax(temperatures)
        if minimum_cbar == maximum_cbar:
            minimum_cbar = -1
            maximum_cbar = 1
    else:
        minimum_cbar = MINIMUM_CBAR
        maximum_cbar = MAXIMUM_CBAR
        # maximum_cbar = np.nanpercentile(temperature, 99.7) + 0.2 * (np.nanpercentile(temperature, 99.5)-np.mean(
        # temperature))

    fig = plt.figure()
    ax = fig.add_subplot(projection='polar')
    clb = plt.colorbar(ax.contourf(phi, theta, temperatures, np.linspace(minimum_cbar, maximum_cbar, 100)),
                       ax=plt.gca(),
                       format=tick.FormatStrFormatter('%.1f'))
    if TRD_RELATIVE_TEMPERATURES:
        clb.ax.set_title(r"$\Delta$T [K]")
    else:
        clb.ax.set_title("T [K]")
    # North at top
    ax.set_theta_zero_location('N')
    # Clockwise rotation
    ax.set_theta_direction(-1)
    plt.title("")


def dtc_plots_multiple_days(dtc_cycles):
    """
     Create subplots for displaying temperature observations across multiple days.

     This function generates subplots to visualize temperature observations for each day in the provided
     dtc_cycles dictionary.

     Args:
         dtc_cycles (dict): A dictionary containing temperature observations for each day.
             Each key represents a day, and the corresponding value is a dictionary with "timestamps" and
             "temperatures" arrays for plotting, as well as "original observation times" and "original observed
              temperatures" arrays for scatter plot.

     Returns:
         None
     """
    num_days = len(dtc_cycles)
    fig_height = min(18 / num_days, 12)  # Limit maximum height to 15 inches
    fig, axs = plt.subplots(num_days, 1, figsize=(8, fig_height), sharex='all', dpi=DPI)

    for idx, (day, day_observations) in enumerate(dtc_cycles.items()):
        times = day_observations["timestamps"]
        temperatures = day_observations["temperatures"]

        print(f"The DTC model coefficients of {day} are:")
        for parameter in day_observations["dtc parameters"]:
            print(parameter)
        print()  # Add a whitespace line at the end

        observation_times = day_observations["original observation times"]
        observed_temperatures = day_observations["original observed temperatures"]

        axs[idx].scatter(observation_times, observed_temperatures, label='initial field temperature', color='b')
        axs[idx].plot(times, temperatures)
        axs[idx].set_xlim([6, 18])
        axs[idx].set_title(f"Day {day}")

        if idx == num_days - 1:
            axs[idx].set_xlabel("Time [h]")

        axs[idx].set_ylabel("Temperature [K]")

    plt.tight_layout()
    plt.show(block=False)
    return fig


def two_dtc_plot_multiple_days(dtc_cycles_1, dtc_cycles_2):
    """
    Create subplots for displaying temperature observations across multiple days for two different DTC cycles.

    This function generates subplots to visualize temperature observations for each day in the provided
    dtc_cycles_1 and dtc_cycles_2 dictionaries.

    Args:
        dtc_cycles_1 (dict): A dictionary containing temperature observations for each day for the first DTC cycle.
        dtc_cycles_2 (dict): A dictionary containing temperature observations for each day for the second DTC cycle.

    Returns:
        None
    """
    num_days = len(dtc_cycles_1)
    fig_height = min(18 / num_days, 12)  # Limit maximum height to 15 inches
    fig, axs = plt.subplots(num_days, 1, figsize=(8, fig_height), sharex='all', dpi=DPI)

    for idx, day in enumerate(dtc_cycles_1.keys()):
        times_1 = dtc_cycles_1[day]["timestamps"]
        temperatures_1 = dtc_cycles_1[day]["temperatures"]

        times_2 = dtc_cycles_2[day]["timestamps"]
        temperatures_2 = dtc_cycles_2[day]["temperatures"]

        observation_times = dtc_cycles_1[day]["original observation times"]
        observed_temperatures = dtc_cycles_1[day]["original observed temperatures"]

        axs[idx].scatter(observation_times, observed_temperatures, label='airborne BBT', color='g')
        axs[idx].plot(times_1, temperatures_1, label='single DTC', color='g')
        axs[idx].plot(times_2, temperatures_2, label='iterative DTC', color='r')
        axs[idx].set_xlim([7, 16])
        axs[idx].set_title(f"Day {day}")

        if idx == num_days - 1:
            axs[idx].set_xlabel("Time [h]")

        axs[idx].set_ylabel("Temperature [K]")
        axs[idx].legend()

    plt.tight_layout()
    plt.show(block=False)
    return fig


def plot_temperatures_of_field_corrections(field_states, metadata_dict):
    """
    Plot scatter values of field corrections.

    Parameters:
        field_states (dict): Dictionary containing field states for each legend name.
                             {str(legend_name): {str(day): set(plane1, plane2, ...)}}
        metadata_dict (dict): Dictionary containing metadata for the flights.

    Returns:
        None
    """
    keys = list(field_states.keys())
    planes = {day: list(field_states[keys[0]][day]) for day in field_states[keys[0]]}

    # Iterate through the legends and scatter values
    for day in planes:
        fig = plt.figure(figsize=FIGSIZE, dpi=DPI)  # Create a new figure

        for legend_name, field_state in field_states.items():
            # get times and temperatures for a field
            time_temperature_dictionary = get_flight_times_and_temperatures(planes, field_state, metadata_dict)
            times = time_temperature_dictionary[day]['observation times']
            temperatures = time_temperature_dictionary[day]['observed temperatures']

            plt.scatter(times, temperatures, label=legend_name)

        plt.xlabel("Observation Times [h]")  # Replace with your desired x-axis label
        plt.ylabel("Brightness Temperatures [K]")  # Replace with your desired y-axis label
        #plt.ylim([295, 310])
        plt.ylim([-9, 3])

        plt.title("Scatter Values of Field Corrections")
        plt.legend()  # Show legend based on labels provided

        plt.grid(True)
        return fig


def plot_polar_plots_and_boxplots(field, metadata):
    figure_objects = {}  # dictionary to store figure objects

    for day in field:
        figure_objects[day] = {}
        for plane in field[day]:
            figure_objects[day][plane] = {}
            figure_objects[day][plane]["polar plot"] = plot_image.plot_3d_polar_surface(field[day][plane], day=day,
                                                                                        plane=plane)
            figure_objects[day][plane]["temperature plot"] = plot_image.create_boxplots(field[day][plane],
                                                                                        metadata[day][plane])

    return figure_objects  # Return the dictionary with figure objects


def plot_upscaled_lst(shape_temperature_dict, shapes_list, observation="Observation 4"):
    """
    Plot upscaled land surface temperature values as an image.

    Parameters:
        shape_temperature_dict (dict): A dictionary mapping shape numbers to temperature values.
        shapes_list (list): A list of Polygon objects representing shapes.
        observation (str): Optional name of the observation. If not provided, the fourth observation is taken.

    Returns:
        matplotlib.figure.Figure: The Matplotlib figure containing the plotted image.

    This function extracts maximum and minimum x, y coordinates from the provided shapes_list and calculates the
    image dimensions and pixel size. It creates an empty image with NaN values, assigns temperature values to shapes,
    and plots the resulting image using Matplotlib. The colorbar displays temperature values in Kelvin.
    """

    # Extract maximum and minimum x, y coordinates from shapes_list
    all_x = []
    all_y = []
    for shape in shapes_list:
        # Convert the Polygon object to a list of coordinates
        x1, y1, x2, y2 = shape.bounds
        all_x.extend([x1, x2])
        all_y.extend([y1, y2])

    min_x, max_x = min(all_x), max(all_x)
    min_y, max_y = min(all_y), max(all_y)

    # Calculate image dimensions and pixel size
    image_width = int((max_x - min_x)) + 1
    image_height = int((max_y - min_y)) + 1

    # Create an empty image with NaN values
    image = np.full((image_height, image_width), np.nan)

    # Assign a number to each shape and set temperature values
    for shape_num, shape in enumerate(shapes_list, start=1):
        if f"Pixel {shape_num}" in shape_temperature_dict:
            temperature_value = shape_temperature_dict[f"Pixel {shape_num}"][observation].get('BBT', np.nan)

            for row in range(image_height):
                for col in range(image_width):
                    x = col + min_x
                    y = row + min_y
                    pixel = Point(x, y)
                    if shape.contains(pixel):
                        image[image_height - 1 - row, col] = temperature_value

    # Create a figure and axis
    fig, ax = plt.subplots()

    # Initialize min and max values
    min_bbt = float('inf')
    max_bbt = float('-inf')

    # Iterate through the dictionary
    for pixel, observations in shape_temperature_dict.items():
        for _, values in observations.items():
            bbt = values['BBT']
            min_bbt = min(min_bbt, bbt)
            max_bbt = max(max_bbt, bbt)

    ax.set_ylabel('distance [m]')
    ax.set_xlabel('distance [m]')
    # Display the resulting image
    im = ax.imshow(image, cmap='viridis', vmin=min_bbt, vmax=max_bbt)
    plt.colorbar(im, ax=ax, format=FuncFormatter(lambda x_t, _: f'{x_t:.1f} K'), label=BBT_STRING)

    plt.title(observation)

    return fig
