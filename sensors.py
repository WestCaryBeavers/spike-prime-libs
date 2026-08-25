"""
Sensor wait-conditions and "drive until sensor triggers" helpers -- distance
sensor stopping, color detection, and color-sensor stop-at-line.

These build on drivebase's DRIVE_PAIR directly (rather than calling into
drivebase.py) so they can start a continuous, unbounded move and cut it the
moment a sensor condition is met.
"""
import color_sensor
import distance_sensor
import motor_pair
import runloop

import config as cfg


# ---------------------------------------------------------------------------
# Distance sensor
# ---------------------------------------------------------------------------

async def wait_until_distance_below(port, threshold_mm):
    """Block until the distance sensor sees an object within threshold_mm.
    distance_sensor.distance() returns -1 when nothing is in range, so that
    case is excluded."""
    await runloop.until(lambda: 0 <= distance_sensor.distance(port) <= threshold_mm)


async def wait_until_distance_above(port, threshold_mm):
    """Block until the distance sensor sees nothing closer than threshold_mm
    (including "nothing in range at all", which reads as -1)."""
    await runloop.until(lambda: distance_sensor.distance(port) < 0
                         or distance_sensor.distance(port) > threshold_mm)


async def drive_until_distance(port, threshold_mm, velocity=cfg.DEFAULT_DRIVE_VELOCITY,
                                steering=0, stop=cfg.DEFAULT_STOP):
    """Drive straight until an object is detected within threshold_mm, then
    stop. Handy for parking against a wall/field-wall a fixed distance away,
    or stopping before a collision."""
    motor_pair.move(cfg.DRIVE_PAIR, steering, velocity=velocity)
    await wait_until_distance_below(port, threshold_mm)
    motor_pair.stop(cfg.DRIVE_PAIR, stop=stop)


# ---------------------------------------------------------------------------
# Color sensor
# ---------------------------------------------------------------------------

async def wait_for_color(port, target_color):
    await runloop.until(lambda: color_sensor.color(port) == target_color)


async def drive_until_color(port, target_color, velocity=cfg.DEFAULT_DRIVE_VELOCITY,
                             steering=0, stop=cfg.DEFAULT_STOP):
    """Drive straight until the color sensor reports target_color (from the
    `color` module, e.g. color.RED), then stop."""
    motor_pair.move(cfg.DRIVE_PAIR, steering, velocity=velocity)
    await wait_for_color(port, target_color)
    motor_pair.stop(cfg.DRIVE_PAIR, stop=stop)


async def drive_until_line(port, velocity=cfg.DEFAULT_DRIVE_VELOCITY, steering=0,
                            reflection_threshold=15, stop=cfg.DEFAULT_STOP):
    """Drive straight until reflected light drops to/below reflection_threshold
    -- i.e. stop at a dark finish/mission line. Calibrate reflection_threshold
    against your actual mat: read color_sensor.reflection(port) on the mat
    background vs. on the line and pick a value between the two."""
    motor_pair.move(cfg.DRIVE_PAIR, steering, velocity=velocity)
    await runloop.until(lambda: color_sensor.reflection(port) <= reflection_threshold)
    motor_pair.stop(cfg.DRIVE_PAIR, stop=stop)


def read_reflection(port):
    return color_sensor.reflection(port)


def read_color(port):
    return color_sensor.color(port)
