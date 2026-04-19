from corrections.directional_corrections.parametric_model import model as pm


def estimate_kernel_value(kernel_name, coefficients, coordinates, geo_param=None):
    """
    Estimates the value of a kernel function for given input parameters.

    Parameters:
        kernel_name (str): The name of the kernel function to estimate.
        coefficients (dict): A dictionary of coefficients including the coefficient values of the kernel function.
        coordinates (dict): A dictionary of coordinates for the kernel function.
        geo_param (dict, optional): A dictionary of geometric parameters for the kernel function.

    Returns:
        The estimated kernel value.
    """
    if "GO" in kernel_name:
        # geometric_coefficients = {key: coefficients[key] for key in ('c_1', 'c_2', 'c_3') if key in coefficients}
        kernel = pm.model(coordinates, kernel_name, parameters=geo_param)

    elif "chen" in kernel_name or "chen_relative_correction" in kernel_name:
        kernel = pm.model(coordinates, kernel_name, hotspot_width=coefficients['b_iter'])
    elif "rl" in kernel_name:
        kernel = pm.model(coordinates, kernel_name, hotspot_width=coefficients['k_iter'])
    else:
        kernel = pm.model(coordinates, kernel_name)

    return kernel
