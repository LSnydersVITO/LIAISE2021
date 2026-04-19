from data_retrieval.general_variables.general_variables_tuneable import *

from upscaling.change_resolution import change_field_resolution, save_upscaled_simulation

for field_number in FIELD_ID_NUMBERS:
    upscaled_field_dict, original_field_dict, pixels = change_field_resolution(field_number)
    save_upscaled_simulation(upscaled_field_dict, original_field_dict, pixels, field_number=field_number)
