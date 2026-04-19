import matplotlib.pyplot as plt
from model_validation.training_and_test import get_directional_corrected_test_data_from_training_data
from statistics import goodness_of_fit
from images.main import plot_polar_plots_and_boxplots
from utils.folder_structure import save_test_results


def full_simulation_test_data():
    """
    Perform a full simulation test including data correction, analysis, and figure generation.

    Returns:
        tuple: A tuple containing two elements:
               - A dictionary with statistical results.
               - A dictionary with generated figures.
    """
    # Obtain corrected test data and related coefficients
    temporal_corrected_field, directional_and_temporal_corrected_field, metadata, trd_coeff, dtc_coeff = \
        get_directional_corrected_test_data_from_training_data()

    # Analysis of results
    max_abs_bias, r_squared, rmse_original, rmse_new = \
        goodness_of_fit.compare_two_dictionaries(temporal_corrected_field, directional_and_temporal_corrected_field)

    # Create a dictionary to store statistical results
    stats = {"maximum absolute bias": max_abs_bias,
             "R²": r_squared,
             "RMSE before correction": rmse_original,
             "RMSE after correction": rmse_new,
             "trd coefficients": trd_coeff,
             "dtc coefficients": dtc_coeff
             }

    # Generate figures using the corrected data and metadata
    figures = plot_polar_plots_and_boxplots(directional_and_temporal_corrected_field, metadata)

    # Display some results and show figures
    print("Maximum Absolute Bias:", max_abs_bias)
    print("R²:", r_squared)
    print("RMSE before correction:", rmse_original)
    print("RMSE after correction:", rmse_new)

    # Display the generated figures
    plt.show()

    # Return the collected statistics and figures
    return stats, figures


def save_simulation_test_data(stats, figures):
    """
    Save simulation test data, including statistics and figures.

    Args:
        stats (dict): A dictionary containing statistical results.
        figures (dict): A dictionary containing generated figures.

    Returns:
        None
    """
    # Call the function to save test results
    save_test_results(stats, figures)
    return


def generate_and_save_validation():
    validation_stats, validation_figures = full_simulation_test_data()
    save_simulation_test_data(validation_stats, validation_figures)

