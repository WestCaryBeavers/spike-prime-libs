"""
Color-sensor line following using a PD(I) controller on reflected light.

This is edge-following: the sensor rides the boundary between the line and
the mat background, steering to keep reflected light at target_reflection
(roughly halfway between the "on the line" and "off the line" readings).
Calibrate target_reflection, and lo/hi readings if you use them, against
your actual mat and lighting -- values vary practice room to competition
table.
"""
import color_sensor
import motor
import motor_pair
import runloop

import config as cfg
from utils import clamp


async def follow_line_for_degrees(degrees, sensor_port=cfg.LEFT_COLOR_PORT,
                                   target_reflection=50, velocity=cfg.DEFAULT_DRIVE_VELOCITY,
                                   kp=1.2, ki=0.0, kd=0.3, max_steering=100,
                                   stop=cfg.DEFAULT_STOP):
    """Follow the line edge for a set number of drive-motor shaft degrees,
    then stop. Distance is tracked off the left drive motor."""
    motor.set_degrees_counted(cfg.LEFT_DRIVE_PORT, 0)
    integral = 0
    last_error = 0

    while abs(motor.relative_position(cfg.LEFT_DRIVE_PORT)) < degrees:
        error = target_reflection - color_sensor.reflection(sensor_port)
        integral += error
        derivative = error - last_error
        last_error = error
        steering = clamp(int(kp * error + ki * integral + kd * derivative),
                          -max_steering, max_steering)
        motor_pair.move(cfg.DRIVE_PAIR, steering, velocity=velocity)
        await runloop.sleep_ms(10)

    motor_pair.stop(cfg.DRIVE_PAIR, stop=stop)


async def follow_line_until_color(sensor_port=cfg.LEFT_COLOR_PORT, stop_color=None,
                                   stop_reflection_below=None, target_reflection=50,
                                   velocity=cfg.DEFAULT_DRIVE_VELOCITY,
                                   kp=1.2, ki=0.0, kd=0.3, max_steering=100,
                                   stop=cfg.DEFAULT_STOP):
    """Follow the line edge until either stop_color is seen or reflection
    drops to/below stop_reflection_below (e.g. a perpendicular black
    cross-line marking a mission stop). Set whichever of the two you need;
    leave the other as None."""
    integral = 0
    last_error = 0

    while True:
        if stop_color is not None and color_sensor.color(sensor_port) == stop_color:
            break
        reflection = color_sensor.reflection(sensor_port)
        if stop_reflection_below is not None and reflection <= stop_reflection_below:
            break

        error = target_reflection - reflection
        integral += error
        derivative = error - last_error
        last_error = error
        steering = clamp(int(kp * error + ki * integral + kd * derivative),
                          -max_steering, max_steering)
        motor_pair.move(cfg.DRIVE_PAIR, steering, velocity=velocity)
        await runloop.sleep_ms(10)

    motor_pair.stop(cfg.DRIVE_PAIR, stop=stop)
