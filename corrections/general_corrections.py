import copy

import numpy as np

from data_retrieval.fields.fields_functions import get_field_state_temperature_differences
from corrections.temporal_corrections.main import temporal_correct_multiple_days
from corrections.directional_corrections.dir_cor import estimate_trd_coefficients_field, directionally_correct_field
from corrections.directional_corrections.dir_variables import *
from corrections.temporal_corrections.temp_corr_variables import *


def convergent_temporal_and_directional_correction(field_init, metadata):
    """
    Apply a convergent temporal and directional correction algorithm to the input field data.

    This function iteratively applies temporal and directional corrections to the input field data
    until a convergence criterion is met.

    Args:
        field_init: Initial field data with temperature values.
        metadata (dict): Metadata containing information about the field data.

    Returns:
        tuple:
            corrections (dict): A dictionary containing correction-related information:
                - "initial temperatures cycles" (dict): Initial temperature cycles as a dictionary.
                - "initial trd coefficients" (dict): Initial TRD coefficients as a dictionary.
                - "final temperatures cycles" (dict): Final temperature cycles after convergence as a dictionary.
                - "final trd coefficients" (dict): Final TRD coefficients after convergence as a dictionary.

            fields (dict): A dictionary containing the field data and corrections:
                - "initial" (dict): Initial field data with temperature values as a dictionary.
                - "before temporal correction" (dict): Field data before temporal correction as a dictionary.
                - "after temporal correction" (dict): Field data after temporal correction as a dictionary.
                - "temporal correction" (dict): Temperature differences after temporal correction as a dictionary.
                - "before directional correction" (dict): Field data before directional correction as a dictionary.
                - "after directional correction" (dict): Field data after directional correction as a dictionary.
                - "directional correction" (dict): Temperature differences after directional correction as a dictionary.
                - "data log" (dict):

    Note:
        If TEMPORAL_CORRECTION_FROM_ALFALFA_GROUND_MEASUREMENTS is True, the function prints a message
        and returns without performing the correction.

    The function iterates until the convergence criterion is met or the maximum number of iterations is reached.
    """
    # Initialize convergence criteria
    if TEMPORAL_CORRECTION_FROM_ALFALFA_GROUND_MEASUREMENTS:
        print(
            "This approach (convergent temporal and directional corrections) is not justified for ground observations."
            " Change the approach or use airborne observations.")
        return

    criterion_limit = CONVERGENCE_CRITERION_LIMIT
    criterion = criterion_limit + 1

    # Initialise
    corrections = {"data log": {}}
    previous_field = copy.deepcopy(field_init)
    fields = {"directional correction": None}
    first_iteration = True
    iteration_count = 1

    # Convergence loop
    while criterion > criterion_limit and iteration_count < MAX_ITERATIONS:
        fields, criterion, temperature_cycles, trd_coefficients = temporal_and_directional_correction(
            copy.deepcopy(field_init),
            previous_field, metadata,
            difference=copy.deepcopy(fields["directional correction"]))

        if first_iteration:
            first_iteration = False
            corrections["initial temperatures cycles"] = temperature_cycles
            corrections["initial trd coefficients"] = trd_coefficients
            fields_single_correction = copy.deepcopy(fields)

        previous_field = copy.deepcopy(fields["after directional correction"])
        corrections['data log'][f"iteration {iteration_count}"] = \
            {"trd coefficients": trd_coefficients,
             "criterion": criterion if iteration_count != 1 else np.nan}

        for day, temperature_cycle in temperature_cycles.items():
            corrections['data log'][f"iteration {iteration_count}"][day] = {}
            corrections['data log'][f"iteration {iteration_count}"][day]["dtc coefficients"] = temperature_cycle[
                "dtc parameters"]

        iteration_count += 1

    #    plot_temperatures_of_field_corrections(field_states=fields,metadata_dict=metadata)
    corrections["final temperatures cycles"] = temperature_cycles
    corrections["final trd coefficients"] = trd_coefficients

    fields_single_and_iterative_correction = {"first iteration": fields_single_correction,
                                              "final correction": fields}

    return corrections, fields_single_and_iterative_correction


def temporal_and_directional_correction(field_init, previous_field, metadata, difference=None):
    """
    Perform temporal and directional correction on field data.

    This function applies a temporal and directional corrections to the input field data.
    If a difference is not provided, it calculates the initial differences.

    Args:
        field_init (numpy.ndarray): Initial field data with temperature values.
        previous_field (numpy.ndarray): Previous corrected field data.
        metadata (dict): Metadata containing information about the field data.
        difference (dict): Temperature differences between field_init and previous_field.

    Returns:
        tuple: A tuple containing:
            - difference (dict): Temperature differences between corrected field and previous_field.
            - criterion (float): Convergence criterion value.
            - field_out (numpy.ndarray): Corrected field data.
    """
    # If there is no initial difference, we take the difference of two identical fields to get the right format for
    # the difference parameter.
    if difference is None:  # no directional correction yet.
        difference, _, _ = get_field_state_temperature_differences(copy.deepcopy(field_init),
                                                                   copy.deepcopy(field_init))

    # Apply temporal correction. Difference is the effect of previous directional correction (if present).
    field_before_temporal_correction, field_after_temporal_correction, difference_temporal_correction, temp_cycles = \
        apply_temporal_correction_in_loop(field_init, difference, metadata)

    # Apply directional correction. Difference is the effect of the previous temporal correction
    field_before_directional_correction, field_after_directional_correction, difference_directional_correction, trd_coefficients = \
        apply_directional_correction_in_loop(field_init, difference_temporal_correction)

    # Calculate criterion value
    difference_successive_directional_corrections, _, criterion = \
        get_field_state_temperature_differences(copy.deepcopy(field_after_directional_correction),
                                                copy.deepcopy(previous_field))
    print(f"criterion: {criterion}")

    field_dictionary = {"initial": field_init,
                        "before temporal correction": field_before_temporal_correction,
                        "after temporal correction": field_after_temporal_correction,
                        "temporal correction": difference_temporal_correction,
                        "before directional correction": field_before_directional_correction,
                        "after directional correction": field_after_directional_correction,
                        "directional correction": difference_directional_correction}

    return field_dictionary, criterion, temp_cycles, trd_coefficients


def apply_temporal_correction_in_loop(field_init, difference, metadata):
    """
    Apply temporal correction to the field data within a loop.

    This function calculates the temperature differences between field_init and difference,
    applies temporal correction using metadata, and returns the intermediate and corrected field data.

    Args:
        field_init (numpy.ndarray): Initial field data with temperature values.
        difference (dict): Temperature differences between field_init and previous_field.
        metadata (dict): Metadata containing information about the field data.

    Returns:
        tuple: A tuple containing:
            - intermediate_field (numpy.ndarray): Intermediate field data after temporal correction.
            - corrected_field (numpy.ndarray): Corrected field data after temporal correction.
            - updated_difference (dict): Updated temperature differences after temporal correction.
    """

    # Calculate the field state based on previous directional correction
    field_in, _, _ = get_field_state_temperature_differences(copy.deepcopy(field_init), copy.deepcopy(difference))

    # Apply temporal correction using the metadata
    temporally_corrected, _, _, temp_cycles = temporal_correct_multiple_days(copy.deepcopy(field_in), metadata)
    field_out = copy.deepcopy(temporally_corrected)

    # Calculate temperature differences after temporal correction
    difference, _, _ = get_field_state_temperature_differences(copy.deepcopy(field_in), copy.deepcopy(field_out))

    return copy.deepcopy(field_in), field_out, difference, temp_cycles


def apply_directional_correction_in_loop(field_init, difference):
    """
    Apply directional correction to the field data within a loop.

    This function calculates the temperature differences between field_init and difference,
    estimates coefficients for directional correction, applies the correction, and returns the intermediate and corrected field data.

    Args:
        field_init (numpy.ndarray): Initial field data with temperature values.
        difference (dict): Temperature differences between field_init and previous_field.

    Returns:
        tuple: A tuple containing:
            - intermediate_field (numpy.ndarray): Intermediate field data before directional correction.
            - corrected_field (numpy.ndarray): Corrected field data after directional correction.
            - updated_difference (dict): Updated temperature differences after directional correction.
    """
    # Calculate the field state based on previous correction
    field_in, _, _ = get_field_state_temperature_differences(copy.deepcopy(field_init), copy.deepcopy(difference))

    # Estimate coefficients for directional correction
    coefficients, _, _, _ = estimate_trd_coefficients_field(copy.deepcopy(field_in))

    # Apply directional correction using the estimated coefficients
    directionally_corrected = directionally_correct_field(copy.deepcopy(field_in), coefficients)
    field_out = copy.deepcopy(directionally_corrected)

    # Calculate temperature differences after directional correction
    difference, _, _ = get_field_state_temperature_differences(copy.deepcopy(field_in), copy.deepcopy(field_out))

    return copy.deepcopy(field_in), field_out, difference, coefficients
