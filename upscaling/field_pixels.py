from shapely.geometry import Polygon
import numpy as np


def find_pixel_squares_for_upscaling(field_shape, resolution):
    """
    Find and return the squares for upscaling a given field shape based on maximum pixel count and optimal offset.

        Parameters:
            -   field_shape (Polygon): The shape of the field.
            -   resolution (int): The resolution for upscaling.

        Returns:
            -   list of Polygon: The list of square geometries that fit within the field shape.

    Note:
        This function calculates the squares for upscaling a field shape based on two criteria:
            1. Maximum pixel count: It first finds the maximum pixel count achievable by varying the offset.
            2. Optimal offset: It determines the optimal offset values to maximize the distance from the bounding box
               edges.

        If no squares can fit within the field, it prints "no pixels" and returns an empty list.
    """

    # Find the maximum pixel count and a list of offset values that achieve this maximum
    max_pixels, list_offset_values = find_max_squares_count(field_shape, resolution)

    # Check if no squares can fit
    if max_pixels == 0:
        print("no pixels")
        return []  # Return an empty list if no pixels can fit

    # Determine the optimal offset values based on maximizing distance from the bounding box edges
    offset_values = find_optimal_offset(list_offset_values, resolution)

    # Calculate the squares that fit fully inside the field shape with the optimal offset
    number_of_squares, squares = calculate_squares_in_shape(field_shape, resolution, offset_values[0], offset_values[1])

    return squares


def find_max_squares_count(shape, square_width):
    """
    Find the maximum count of squares that fit within a field shape for different offsets and return all offsets.

        Parameters:
            - shape (Polygon): The shape of the field.
            - square_width (int): The size of the squares.

        Returns:
            - int: The maximum count of squares that fit.
            - list of tuples: A list of offset values (x_offset, y_offset) that achieve the maximum count.

    Note:
        The function iterates through different offsets and calculates the count of squares
        that fit within the field shape for each offset. It returns both the maximum count
        and a list of offset values that achieve the maximum count.
    """
    # Ensure the field_shape is a valid Polygon
    if not isinstance(shape, Polygon):
        raise ValueError("Field shape must be a valid Polygon.")

    # Calculate the maximum offset based on the available space and square size
    max_offset = square_width - 1

    max_count = 0  # Initialize the maximum count
    max_offset_values = []  # Initialize a list of offset values that achieve the maximum count

    # Iterate through different offsets
    for x_offset in range(0, max_offset + 1):
        for y_offset in range(0, max_offset + 1):
            number_of_squares, _ = calculate_squares_in_shape(shape, square_width, x_offset, y_offset)

            if number_of_squares > max_count:
                # Found a new maximum count, update the max_count and reset the list of offset values
                max_count = number_of_squares
                max_offset_values = [(x_offset, y_offset)]
            elif number_of_squares == max_count:
                # Found another offset that achieves the same maximum count, add it to the list
                max_offset_values.append((x_offset, y_offset))

    return max_count, max_offset_values


def calculate_squares_in_shape(complex_shape, square_size, offset_x=0, offset_y=0):
    """
    Calculate the number of squares of a given size that fit fully inside a complex shape.

        Parameters:
            -   complex_shape (Polygon): The complex shape within which squares should fit.
            -   square_size (float): The size of the squares.
            -   offset_x (float, optional): Horizontal offset for positioning the grid of squares (default: 0).
            -   offset_y (float, optional): Vertical offset for positioning the grid of squares (default: 0).

       Returns:
            tuple: A tuple containing the following:
                - int: The number of squares that fit fully inside the complex shape.
                - list of Polygon: The list of square geometries that fit within the complex shape.
    """

    # Ensure the complex_shape is a valid Polygon
    if not isinstance(complex_shape, Polygon):
        raise ValueError("Complex shape must be a valid Polygon.")

    # Calculate the dimensions of the bounding box of the complex shape and convert them to integers
    min_x, min_y, max_x, max_y = map(int, complex_shape.bounds)

    # Calculate the size of squares that fit within the complex shape
    square_width = square_height = square_size

    # Create a grid of squares within the bounding box with the specified offsets
    x_coords = np.arange(min_x, max_x, square_width) + offset_x
    y_coords = np.arange(min_y, max_y, square_height) + offset_y

    # Initialize the list of squares
    squares = []

    # Count the squares that intersect with the complex shape
    count = 0
    for x in x_coords:
        for y in y_coords:
            square = Polygon(
                [(x, y), (x + square_width, y), (x + square_width, y + square_height), (x, y + square_height)])

            if square.within(complex_shape):
                count += 1
                squares.append(square)

    return count, squares


def find_optimal_offset(offset_values, square_size):
    """
    Find the offset combination that is farthest from the bounding_box.

        Parameters:
            - offset_values (list of tuples): A list of offset values (x_offset, y_offset).
            - square_size (int): The size of the squares.

        Returns:
            - tuple: The offset values (x_offset, y_offset) farthest from the bounding box edges.
    """

    max_weight = -1  # Initialize the maximum weight
    max_weight_offset = None  # Initialize the offset with the highest weight

    for x_offset, y_offset in offset_values:
        weight = x_offset * (square_size - x_offset) * y_offset * (square_size - y_offset)

        if weight > max_weight:
            # Found a new maximum weight, update the max_weight and max_weight_offset
            max_weight = weight
            max_weight_offset = (x_offset, y_offset)

    return max_weight_offset
