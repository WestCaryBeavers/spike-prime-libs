"""
Dual-motor drivebase control: straight driving, gyro-corrected straight
driving, gyro turns, and pivot turns.

Conventions used throughout this module:
  * Yaw is read from motion_sensor.tilt_angles()[0], in decidegrees
    (tenths of a degree) -- e.g. a 90 degree turn is 900. This matches
    what motion_sensor.reset_yaw() takes as input.
  * Positive yaw = turning right (clockwise, seen from above the robot).
    If your robot turns the wrong way for a given sign, either swap
    LEFT_DRIVE_PORT/RIGHT_DRIVE_PORT in config.py or flip the sign in
    the call site -- it depends on which physical side each port drives.
  * "steering" follows the motor_pair convention: -100..100, 0 = straight,
    positive = curve right.
  * Functions ending in _for_degrees take *motor shaft* degrees. Functions
    taking distance_mm convert to shaft degrees using WHEEL_DIAMETER_MM.

Call init() once at the start of your program before using anything else
in this module.
"""
import math

import motor
import motor_pair
import motion_sensor
import runloop

import config as cfg
from utils import clamp


def init():
    """Pair the drive motors. Call once at program start."""
    motor_pair.pair(cfg.DRIVE_PAIR, cfg.LEFT_DRIVE_PORT, cfg.RIGHT_DRIVE_PORT)


def mm_to_degrees(distance_mm):
    """Convert a straight-line distance to drive-motor shaft degrees."""
    wheel_circumference_mm = math.pi * cfg.WHEEL_DIAMETER_MM
    return (distance_mm / wheel_circumference_mm) * 360


def current_yaw():
    """Current heading in decidegrees (tenths of a degree)."""
    return motion_sensor.tilt_angles()[0]


def reset_heading(angle_degrees=0):
    motion_sensor.reset_yaw(angle_degrees * 10)


# ---------------------------------------------------------------------------
# Straight driving
# ---------------------------------------------------------------------------

async def drive_for_degrees(degrees, velocity=cfg.DEFAULT_DRIVE_VELOCITY,
                             steering=0, stop=cfg.DEFAULT_STOP):
    """Drive both wheels for a set number of motor shaft degrees. Open loop
    (no gyro correction) -- relies on motor_pair's built-in wheel sync."""
    await motor_pair.move_for_degrees(cfg.DRIVE_PAIR, degrees, steering,
                                       velocity=velocity, stop=stop)


async def drive_distance(distance_mm, velocity=cfg.DEFAULT_DRIVE_VELOCITY,
                          steering=0, stop=cfg.DEFAULT_STOP):
    """Drive a straight-line distance in mm (negative = backward). Open loop."""
    degrees = mm_to_degrees(distance_mm)
    await drive_for_degrees(degrees, velocity=velocity, steering=steering, stop=stop)


async def drive_distance_gyro(distance_mm, velocity=cfg.DEFAULT_DRIVE_VELOCITY,
                               kp=2.0, stop=cfg.DEFAULT_STOP):
    """Drive a straight-line distance in mm, using the gyro to correct for
    drift (wheel slip, uneven mats, etc). Holds whatever heading the robot
    is facing when the call starts."""
    target_degrees = abs(mm_to_degrees(distance_mm))
    direction = 1 if distance_mm >= 0 else -1
    heading = current_yaw()

    motor.set_degrees_counted(cfg.LEFT_DRIVE_PORT, 0)
    traveled = 0
    while traveled < target_degrees:
        error = heading - current_yaw()
        steering = clamp(int(error * kp / 10), -100, 100)
        motor_pair.move(cfg.DRIVE_PAIR, steering, velocity=direction * velocity)
        traveled = abs(motor.relative_position(cfg.LEFT_DRIVE_PORT))
        await runloop.sleep_ms(10)
    motor_pair.stop(cfg.DRIVE_PAIR, stop=stop)


# ---------------------------------------------------------------------------
# Gyro turns (turn in place)
# ---------------------------------------------------------------------------

async def turn_to_heading(target_degrees, velocity=cfg.DEFAULT_TURN_VELOCITY,
                           tolerance_degrees=2, stop=cfg.DEFAULT_STOP):
    """Turn in place to an absolute heading (degrees, relative to the last
    reset_heading() / reset_yaw() call)."""
    target = target_degrees * 10
    tolerance = tolerance_degrees * 10
    while True:
        error = target - current_yaw()
        if abs(error) <= tolerance:
            break
        direction = 1 if error > 0 else -1
        motor_pair.move_tank(cfg.DRIVE_PAIR, direction * velocity, -direction * velocity)
        await runloop.sleep_ms(10)
    motor_pair.stop(cfg.DRIVE_PAIR, stop=stop)


async def turn_degrees(relative_degrees, velocity=cfg.DEFAULT_TURN_VELOCITY,
                        tolerance_degrees=2, stop=cfg.DEFAULT_STOP):
    """Turn in place by a relative amount (positive = right, negative = left)."""
    target_degrees = (current_yaw() / 10) + relative_degrees
    await turn_to_heading(target_degrees, velocity=velocity,
                           tolerance_degrees=tolerance_degrees, stop=stop)


# ---------------------------------------------------------------------------
# Pivot turns (rotate around one wheel instead of spinning in place)
# ---------------------------------------------------------------------------

async def pivot_turn(relative_degrees, velocity=cfg.DEFAULT_TURN_VELOCITY,
                      pivot_side="left", tolerance_degrees=2, stop=cfg.DEFAULT_STOP):
    """Rotate by a relative amount while keeping one wheel planted.
    pivot_side="left" keeps the left wheel still and swings the right wheel
    (and vice versa). Useful when there isn't room to spin in place, or an
    attachment needs to stay over a fixed spot on the mat."""
    target = current_yaw() + relative_degrees * 10
    moving_velocity = velocity if relative_degrees > 0 else -velocity
    tolerance = tolerance_degrees * 10

    while abs(target - current_yaw()) > tolerance:
        if pivot_side == "left":
            motor_pair.move_tank(cfg.DRIVE_PAIR, 0, moving_velocity)
        else:
            motor_pair.move_tank(cfg.DRIVE_PAIR, moving_velocity, 0)
        await runloop.sleep_ms(10)
    motor_pair.stop(cfg.DRIVE_PAIR, stop=stop)


async def stop_drive(stop=cfg.DEFAULT_STOP):
    motor_pair.stop(cfg.DRIVE_PAIR, stop=stop)
