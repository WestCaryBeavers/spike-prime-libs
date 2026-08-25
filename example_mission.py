"""
Example program showing how the library modules fit together. This is not
a real mission -- it's a smoke test / usage reference. Copy the pattern
into your own mission files rather than editing this one.

To run on the hub: add config.py, utils.py, drivebase.py, attachments.py,
sensors.py, line_follow.py, and this file to a SPIKE App Python project as
extra files (see README.md), then run this file.
"""
import color
import motion_sensor
import runloop

import config as cfg
import drivebase
import attachments
import sensors
import line_follow
import utils


async def main():
    drivebase.init()

    # Zero the gyro and wait for the hub to be still first so the reading
    # is trustworthy.
    while not motion_sensor.stable():
        await runloop.sleep_ms(20)
    drivebase.reset_heading(0)

    # Known starting position for the arm before the run starts.
    await attachments.run_attachment_until_stalled(cfg.ATTACHMENT_PORTS["left_arm"])

    # Drive out from base, holding a straight heading with gyro correction.
    await drivebase.drive_distance_gyro(500)

    # Turn 90 degrees right in place.
    await drivebase.turn_degrees(90)

    # Pivot 45 degrees left around the right wheel (e.g. to swing around an
    # obstacle without needing extra clearance).
    await drivebase.pivot_turn(-45, pivot_side="right")

    # Approach a wall and stop 30mm short of it.
    if cfg.DISTANCE_PORT is not None:
        await sensors.drive_until_distance(cfg.DISTANCE_PORT, 30)

    # Follow a line for up to 800 motor-degrees, stopping early if a black
    # cross-line is crossed.
    await line_follow.follow_line_until_color(
        sensor_port=cfg.LEFT_COLOR_PORT, stop_reflection_below=10)

    # Raise the arm to complete a mission.
    await attachments.run_attachment(cfg.ATTACHMENT_PORTS["left_arm"], -90, 400)

    await utils.beep()
    await utils.stop_all()


runloop.run(main())
