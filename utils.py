"""
Small helpers shared by the rest of the library, plus general-purpose
utilities (stop everything, beep) useful in mission code directly.
"""
import motor
import motor_pair
import runloop
import sound

import config as cfg


def clamp(value, low, high):
    return max(low, min(high, value))


async def stop_all(stop=cfg.DEFAULT_STOP):
    """Stop the drivebase and every configured attachment motor. Handy as a
    safety call at the very start or end of a mission function."""
    motor_pair.stop(cfg.DRIVE_PAIR, stop=stop)
    for attachment_port in cfg.ATTACHMENT_PORTS.values():
        motor.stop(attachment_port, stop=stop)


async def beep(frequency=880, duration_ms=200, volume=100):
    """Short confirmation beep -- handy for marking mission checkpoints
    while testing. Verify sound.beep's exact parameter order against your
    SPIKE App autocomplete if it doesn't sound right."""
    await sound.beep(frequency, duration_ms, volume)


async def wait_ms(duration_ms):
    await runloop.sleep_ms(duration_ms)
