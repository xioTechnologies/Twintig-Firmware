from datetime import datetime

import cliny as cli
import numpy as np
import ximu3
import ximu3csv

try:
    twintig_connection = ximu3.helpers.connect("Twintig")

    imu_connections = ximu3.helpers.mux_connect_dict(twintig_connection, 20)

    for imu_connection in imu_connections.values():
        ximu3.helpers.send_command(imu_connection, "factory")
        ximu3.helpers.send_command(imu_connection, "gyroscope_offset", [0, 0, 0])
        ximu3.helpers.send_command(imu_connection, "bias_correction", False)
        ximu3.helpers.send_command(imu_connection, "apply")

    data_logger = ximu3.helpers.DataLogger(list(imu_connections.values()), seconds=5, overwrite=True)

    csv_connections = ximu3csv.read(data_logger.path)

    for csv_connection in csv_connections:
        imu_connection = imu_connections[csv_connection.device_name]

        offset: np.ndarray = csv_connection.inertial.gyroscope_xyz.mean(axis=0)

        ximu3.helpers.send_command(imu_connection, "calibration_date", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        ximu3.helpers.send_command(imu_connection, "gyroscope_offset", offset.tolist())
        ximu3.helpers.send_command(imu_connection, "save")
        ximu3.helpers.send_command(imu_connection, "blink")

    data_logger.delete()

    cli.print_success("Complete")

except Exception as ex:
    cli.print_error(ex)
