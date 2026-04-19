import ftplib


def connect_to_server(ftp_configuration, working_directory_path):
    """
    Connects to an FTP server, sets the encoding to UTF-8, changes the working directory,
    and returns the connected FTP server object.

    Returns:
    - ftp_server: An FTP server object connected to the server specified by FTP_HOSTNAME,
    FTP_USERNAME, and FTP_PASSWORD. The working directory is set to working_directory_path.

    Raises:
    - ftplib.error_perm: If there is an error during the connection, encoding setup, or
      working directory change.
    """
    # Connect to server
    ftp_server = ftplib.FTP(ftp_configuration["ftp_hostname"],
                            ftp_configuration["ftp_username"],
                            ftp_configuration["ftp_password"])

    ftp_server.encoding = ftp_configuration["ftp_encoding"]

    # Set current working directory
    ftp_server.cwd(working_directory_path)

    return ftp_server


