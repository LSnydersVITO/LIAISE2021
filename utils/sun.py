from datetime import datetime

import utm
import datetime
import pvlib
from data_retrieval.ftp_data_retrieval.variables.ftp_fixed_variables import TIME_POSITION_STRING


def get_solar_angles(filename, east, north, number, north_hem=True):
    """
    This function calculates the solar zenith and azimuth angles for a given filename, easting, northing
    and zone number.

    Input:
    filename: a string representing the name of the file.
    east: a float representing the easting coordinate.
    north: a float representing the northing coordinate.
    number: an integer representing the UTM zone number.
    north_hem: a boolean indicating whether the location is in the northern hemisphere (default is True).

    Output:
    solar_zenith: a float representing the solar zenith angle in degrees.
    solar_azimuth: a float representing the solar azimuth angle in degrees.
    """
    lat, long = utm.to_latlon(easting=east, northing=north, zone_number=number, northern=north_hem)
    date = get_datetime_from_ftp_filename(filename)
    scene = pvlib.location.Location(latitude=lat, longitude=long, tz='UTC', altitude=0, name="scene")
    solar_position = scene.get_solarposition(date)
    return solar_position["zenith"][0], solar_position["azimuth"][0]


def get_datetime_from_ftp_filename(filename):
    """ Gives the datetime object of the file based on its name.
    :param filename: Name of the .dat file
    :return: datetime object
    """
    date = datetime.datetime(year=int(filename[TIME_POSITION_STRING["start year"]:TIME_POSITION_STRING["end year"]]),
                             month=int(filename[TIME_POSITION_STRING["start month"]:TIME_POSITION_STRING["end month"]]),
                             day=int(filename[TIME_POSITION_STRING["start day"]:TIME_POSITION_STRING["end day"]]),
                             hour=int(filename[TIME_POSITION_STRING["start hour"]:TIME_POSITION_STRING["end hour"]]),
                             minute=int(filename[TIME_POSITION_STRING["start minute"]:
                                                 TIME_POSITION_STRING["end minute"]]),
                             second=int(filename[TIME_POSITION_STRING["start second"]:
                                                 TIME_POSITION_STRING["end second"]]))
    return date
