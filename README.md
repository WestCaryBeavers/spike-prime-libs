# FLL robot library

Reusable Python driving functions for the SPIKE Prime hub, targeting the
async `hub`/`motor`/`motor_pair`/`motion_sensor`/`color_sensor`/`distance_sensor`/
`runloop` module API (the same API your `master-library.llsp3` project already
uses) rather than the older synchronous `spike` package.

## Files

| File | Purpose |
|---|---|
| `config.py` | All port assignments and robot geometry/defaults. **Edit this per robot.** |
| `drivebase.py` | Dual-motor driving: straight (open loop + gyro-corrected), gyro turns, pivot turns. |
| `attachments.py` | Driving attachment/arm motors, including stall-based zeroing. |
| `sensors.py` | Distance-sensor stop conditions, color detection, stop-at-line. |
| `line_follow.py` | PD(I) color-sensor line following (edge following). |
| `utils.py` | `stop_all()`, `beep()`, `clamp()`. |
| `example_mission.py` | End-to-end usage example / smoke test — not a real mission. |

## Setup per robot

1. Edit `config.py`: set `LEFT_DRIVE_PORT`/`RIGHT_DRIVE_PORT`, `ATTACHMENT_PORTS`,
   sensor ports, and measure `WHEEL_DIAMETER_MM`/`AXLE_TRACK_MM`.
2. Call `drivebase.init()` once at the start of every program before using
   any drivebase/sensors/line_follow function (it pairs the drive motors).
3. Every function is `async` — call with `await` inside a coroutine, and
   run the whole program via `runloop.run(main())`, same as your existing
   sample project.

## Using this in a SPIKE App project

The SPIKE App supports multi-file Python projects: open a project, and in
the file panel add these `.py` files as **extra files**, then `import` them
from your main program (as `example_mission.py` does). Only add the modules
a given project actually uses to keep it light.

## Units / conventions

- Yaw/heading: decidegrees internally (`motion_sensor.tilt_angles()`,
  `reset_yaw()`), but `drivebase`'s public functions (`turn_degrees`,
  `turn_to_heading`, `pivot_turn`) take plain degrees.
- Positive yaw/turn = clockwise (turning right), seen from above the robot.
- `steering`: -100..100, 0 = straight, positive = curve right (matches
  `motor_pair`'s own convention).
- Distances: mm for `drive_distance*`, motor shaft degrees for
  `drive_for_degrees` and attachment functions.

If turn direction or steering sign comes out backwards on your robot, it's
almost always because `LEFT_DRIVE_PORT`/`RIGHT_DRIVE_PORT` in `config.py`
don't match which physical side each port actually drives — fix it there
rather than flipping signs at each call site.

## Before you trust this in competition

A few names were confirmed against your existing `master-library.llsp3`
sample and community SPIKE Prime code, but weren't 100% independently
verified against LEGO's official reference for your exact firmware version.
Check these against your SPIKE App's Python autocomplete (type e.g. `motor.`
in the editor) the first time you run each module, and fix if named
differently:

- `motor.BRAKE` / `motor.COAST` / `motor.HOLD` (stop-mode constants)
- `motor.set_degrees_counted()` / `motor.relative_position()` (used for
  distance tracking during gyro-corrected driving and line following)
- `sound.beep()`'s exact parameter order (`utils.beep`)

Everything else (`motor_pair.move`/`move_for_degrees`/`move_tank`,
`motion_sensor.tilt_angles`/`reset_yaw`, `color_sensor.color`/`reflection`,
`distance_sensor.distance`, `runloop.until`/`sleep_ms`) was confirmed via
your own sample project and/or current SPIKE Prime community references.

Run `example_mission.py` on an actual hub on a real mat before relying on
any of this in a match — tune `kp`/`kd` in `drive_distance_gyro` and
`line_follow`, and `reflection_threshold`/`target_reflection`, against your
specific mat and lighting.
