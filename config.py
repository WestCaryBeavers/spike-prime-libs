"""
Robot-specific hardware configuration.

Edit THIS file to match your robot's actual port wiring and geometry.
Every other module (drivebase, attachments, sensors, line_follow, utils)
reads only from here, so re-wiring a robot or building a new one only
ever means editing this one file.

Verify the exact constant names below (motor.BRAKE / motor.HOLD / motor.COAST,
motor_pair.PAIR_1, etc.) against your SPIKE App's Python autocomplete
(type "motor." in the app and see what it suggests) before trusting this
in competition -- a couple of firmware versions have shuffled names.
"""
from hub import port
import motor
import motor_pair

# ---------------------------------------------------------------------------
# Drivebase
# ---------------------------------------------------------------------------
LEFT_DRIVE_PORT = port.A
RIGHT_DRIVE_PORT = port.B
DRIVE_PAIR = motor_pair.PAIR_1

# Chassis geometry in mm -- used to convert straight-line distance to motor
# shaft degrees. Measure your own wheel diameter; don't trust the LEGO part
# number's nominal size, tire squash changes the effective diameter slightly.
WHEEL_DIAMETER_MM = 56
AXLE_TRACK_MM = 114  # distance between the two drive wheels' contact patches

# ---------------------------------------------------------------------------
# Attachments
# ---------------------------------------------------------------------------
# One entry per attachment motor on the robot. attachments.py functions just
# take a port constant, so this dict is only a convenient, named place to
# keep track of what's plugged in where.
ATTACHMENT_PORTS = {
    "left_arm": port.C,
    "right_arm": port.D,
}

# ---------------------------------------------------------------------------
# Sensors
# ---------------------------------------------------------------------------
LEFT_COLOR_PORT = port.E
RIGHT_COLOR_PORT = port.F
DISTANCE_PORT = None  # e.g. port.C -- set to None if no distance sensor is attached

# ---------------------------------------------------------------------------
# Defaults
# ---------------------------------------------------------------------------
DEFAULT_DRIVE_VELOCITY = 360       # deg/s at the wheel
DEFAULT_TURN_VELOCITY = 200        # deg/s at the wheel, during gyro turns/pivots
DEFAULT_ATTACHMENT_VELOCITY = 300  # deg/s at the attachment motor
DEFAULT_STOP = motor.BRAKE         # motor.COAST | motor.BRAKE | motor.HOLD
