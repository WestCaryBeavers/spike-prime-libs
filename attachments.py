"""
Attachment motor control: driving arms/mechanisms attached to the robot
(anything on a motor port that isn't a drive wheel).

Every function takes the attachment's port directly -- e.g.
    import config as cfg
    await attachments.run_attachment(cfg.ATTACHMENT_PORTS["left_arm"], 90, 400)
"""
import motor
import runloop

import config as cfg


async def run_attachment(port, degrees, velocity=cfg.DEFAULT_ATTACHMENT_VELOCITY,
                          stop=cfg.DEFAULT_STOP):
    """Run an attachment motor a relative number of degrees (negative =
    reverse direction)."""
    await motor.run_for_degrees(port, degrees, velocity, stop=stop)


async def run_attachment_for_time(port, duration_ms, velocity=cfg.DEFAULT_ATTACHMENT_VELOCITY,
                                   stop=cfg.DEFAULT_STOP):
    await motor.run_for_time(port, duration_ms, velocity, stop=stop)


async def run_attachment_to_position(port, position_degrees,
                                      velocity=cfg.DEFAULT_ATTACHMENT_VELOCITY,
                                      direction=motor.SHORTEST_PATH, stop=cfg.DEFAULT_STOP):
    """Run to an absolute 0-359 degree position on the motor's internal
    rotation sensor -- good for repeatable "arm up" / "arm down" positions
    once you know the motor's absolute angle at each."""
    await motor.run_to_position(port, position_degrees, direction, velocity, stop=stop)


async def run_attachment_until_stalled(port, velocity=200, stop=cfg.DEFAULT_STOP,
                                        stall_velocity_threshold=15,
                                        sample_ms=20, min_run_ms=150):
    """Drive an attachment motor until it stalls against a hard mechanical
    stop, then brake/hold. Great for zeroing an arm against the robot frame
    at the start of a mission so its position is known regardless of where
    it was left after the last run.

    min_run_ms gives the motor time to get moving before stall detection
    kicks in, so it doesn't false-trigger on the initial jolt from rest.
    """
    elapsed_ms = 0
    motor.run(port, velocity)
    while True:
        await runloop.sleep_ms(sample_ms)
        elapsed_ms += sample_ms
        if elapsed_ms >= min_run_ms and abs(motor.velocity(port)) < stall_velocity_threshold:
            break
    motor.stop(port, stop=stop)


async def stop_attachment(port, stop=cfg.DEFAULT_STOP):
    motor.stop(port, stop=stop)
