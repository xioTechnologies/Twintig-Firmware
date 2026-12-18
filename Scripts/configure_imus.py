import json
from fnmatch import fnmatch

import cliny as cli
import ximu3

try:
    with open("configuration_a.json") as file:  # edit to select configuration file
        configuration = json.load(file)

    print("\n".join(configuration["description"]))

    twintig_connection = ximu3.helpers.connect("Twintig")

    imu_connections = ximu3.helpers.mux_connect_dict(twintig_connection, 20)

    for step in configuration["script"]:
        for connection in (c for n, c in imu_connections.items() if any(fnmatch(n, a) for a in step["names"])):
            for command in step["commands"]:
                ximu3.helpers.send_command(connection, json=command)

    cli.print_success("Complete")

except Exception as ex:
    cli.print_error(ex)
