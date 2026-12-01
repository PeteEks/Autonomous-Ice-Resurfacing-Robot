import math
from controller import Robot

robot = Robot()
timestep = int(robot.getBasicTimeStep())
dt_s = timestep / 1000.0

motor_names = [
    "left_front_motor",
    "left_rear_motor",
    "right_front_motor",
    "right_rear_motor",
]

sensor_names = [
    "left_front_sensor",
    "left_rear_sensor",
    "right_front_sensor",
    "right_rear_sensor",
]

motors = {}
sensors = {}

for name in motor_names:
    motor = robot.getDevice(name)
    if motor is not None:
        motor.setPosition(float("inf"))
        motor.setVelocity(0.0)
        motors[name] = motor

for name in sensor_names:
    sensor = robot.getDevice(name)
    if sensor is not None:
        sensor.enable(timestep)
        sensors[name] = sensor

lidar = robot.getDevice("lidar")
if lidar is not None:
    lidar.enable(timestep)
    lidar.enablePointCloud()

OBSTACLE_STOP_DIST = 3.0
END_ODOM_LIMIT_X = 25.5
END_ZONE_SAFE_X = 60.0
WAIT_AFTER_ENCOUNTER_S = 1.8
COOLDOWN_AFTER_ENCOUNTER_S = 2.0

LANES_Z = [
    0.0,
    -0.70, 0.70,
    -1.40, 1.40,
    -2.10, 2.10,
    -2.80, 2.80,
    -3.50, 3.50,
    -4.20, 4.20,
    -4.90, 4.90,
    -5.60, 5.60,
    -6.30, 6.30,
]

WHEEL_RADIUS = 0.28
CRUISE_SPEED_MPS = 1.25
SHIFT_SPEED_MPS = 0.45
TURN_SPEED_RAD_S = 1.65
TURN_180_S = 9.62
TURN_90_S = 4.98

FORWARD_SIGN = 1.0
TURN_SIGN = 1.0


def set_wheel_velocities(left_rad_s: float, right_rad_s: float) -> None:
    l_cmd = FORWARD_SIGN * left_rad_s
    r_cmd = FORWARD_SIGN * right_rad_s
    for m_name in ("left_front_motor", "left_rear_motor"):
        if m_name in motors:
            motors[m_name].setVelocity(l_cmd)
    for m_name in ("right_front_motor", "right_rear_motor"):
        if m_name in motors:
            motors[m_name].setVelocity(r_cmd)


def front_obstacle_distance(ranges) -> float:
    if not ranges:
        return math.inf
    n = len(ranges)
    half_win = max(1, n // 4)
    front_slice = list(ranges[:half_win]) + list(ranges[-half_win:])
    vals = [
        r for r in front_slice
        if r is not None and not math.isnan(r) and not math.isinf(r) and r > 0.05
    ]
    return min(vals) if vals else math.inf


state = "DRIVE_LANE"
lane_idx = 0
dir_x = -1.0
est_x = 0.0
est_z = 0.0
target_z = LANES_Z[0]
turn_rem_s = 0.0
turn_dir = 1.0
shift_rem_s = 0.0
shift_dir_z = 0.0
encounter_elapsed_s = 0.0
obstacle_cooldown_steps = 0
step = 0
last_lf = 0.0
last_rf = 0.0

print("=== ICE RESURFACING CONTROLLER STARTED (FULL 180 U-TURN TUNED) ===")

while robot.step(timestep) != -1:
    step += 1

    if obstacle_cooldown_steps > 0:
        obstacle_cooldown_steps -= 1

    lf_dev = sensors.get("left_front_sensor")
    rf_dev = sensors.get("right_front_sensor")
    if lf_dev is not None and rf_dev is not None:
        lf = lf_dev.getValue()
        rf = rf_dev.getValue()
        if step == 1:
            last_lf, last_rf = lf, rf
        else:
            dl = (lf - last_lf) * WHEEL_RADIUS * FORWARD_SIGN
            dr = (rf - last_rf) * WHEEL_RADIUS * FORWARD_SIGN
            last_lf, last_rf = lf, rf
            if state == "DRIVE_LANE":
                est_x += 0.5 * (dl + dr) * dir_x

    ranges = lidar.getRangeImage() if lidar is not None else None
    d_front = front_obstacle_distance(ranges)

    if step % 25 == 0:
        print(
            f"[STEP {step}] state={state} lane={lane_idx} "
            f"dir_x={dir_x:+.0f} x={est_x:.2f} z={est_z:.2f} d_front={d_front:.2f}m"
        )

    if state == "DRIVE_LANE":
        limit_x = (END_ODOM_LIMIT_X * 2.05) if lane_idx >= 1 else END_ODOM_LIMIT_X
        if abs(est_x) >= limit_x:
            set_wheel_velocities(0.0, 0.0)
            lane_idx = (lane_idx + 1) % len(LANES_Z)
            target_z = LANES_Z[lane_idx]
            dz = target_z - est_z
            prev_dir_x = dir_x
            dir_x *= -1.0
            est_x = 0.0
            if abs(dz) < 0.08:
                turn_dir = 1.0
                turn_rem_s = TURN_180_S
                state = "TURN_180"
                print(f"[STEP {step}] Paatyraja -> Taykaannos 180 deg kohti toista paatya (kaista {lane_idx}).")
            else:
                shift_dir_z = 1.0 if dz >= 0.0 else -1.0
                shift_rem_s = abs(dz) / SHIFT_SPEED_MPS
                turn_dir = prev_dir_x * shift_dir_z
                turn_rem_s = TURN_90_S
                state = "TURN_TO_SHIFT"
                print(f"[STEP {step}] Paatyraja -> Siirtyma {dz:+.2f} m kaistalle {lane_idx} (z={target_z:.2f}).")
            continue

        in_play_zone = abs(est_x) < END_ZONE_SAFE_X
        if in_play_zone and obstacle_cooldown_steps == 0 and d_front <= OBSTACLE_STOP_DIST:
            set_wheel_velocities(0.0, 0.0)
            state = "ENCOUNTER_WAIT"
            encounter_elapsed_s = 0.0
            print(f"[STEP {step}] Este {d_front:.2f} m paassa -> Pysahdys {WAIT_AFTER_ENCOUNTER_S:.1f} s.")
            continue

        spd = CRUISE_SPEED_MPS / WHEEL_RADIUS
        set_wheel_velocities(spd, spd)

    elif state == "ENCOUNTER_WAIT":
        set_wheel_velocities(0.0, 0.0)
        encounter_elapsed_s += dt_s
        if encounter_elapsed_s >= WAIT_AFTER_ENCOUNTER_S:
            obstacle_cooldown_steps = max(1, int(round(COOLDOWN_AFTER_ENCOUNTER_S / dt_s)))
            state = "DRIVE_LANE"
            print(f"[STEP {step}] Jatketaan ajoa kaistalla (d_front={d_front:.2f}m, elapsed={encounter_elapsed_s:.1f}s) {lane_idx}.")
            continue

    elif state == "TURN_180":
        if turn_rem_s > 0.0:
            turn_rem_s -= min(dt_s, turn_rem_s)
            s = turn_dir * TURN_SIGN
            set_wheel_velocities(-s * TURN_SPEED_RAD_S, s * TURN_SPEED_RAD_S)
        else:
            set_wheel_velocities(0.0, 0.0)
            est_x = 0.0
            state = "DRIVE_LANE"
            print(f"[STEP {step}] Taykaannos valmis -> Ajetaan kohti toista paatya (dir_x={dir_x:+.0f}).")

    elif state == "TURN_TO_SHIFT":
        if turn_rem_s > 0.0:
            turn_rem_s -= min(dt_s, turn_rem_s)
            s = turn_dir * TURN_SIGN
            set_wheel_velocities(-s * TURN_SPEED_RAD_S, s * TURN_SPEED_RAD_S)
        else:
            set_wheel_velocities(0.0, 0.0)
            state = "SHIFT_LANE"

    elif state == "SHIFT_LANE":
        if shift_rem_s > 0.0:
            step_dt = min(dt_s, shift_rem_s)
            shift_rem_s -= step_dt
            est_z += shift_dir_z * SHIFT_SPEED_MPS * step_dt
            spd = SHIFT_SPEED_MPS / WHEEL_RADIUS
            set_wheel_velocities(spd, spd)
        else:
            set_wheel_velocities(0.0, 0.0)
            est_z = target_z
            turn_dir = prev_dir_x * shift_dir_z
            turn_rem_s = TURN_90_S
            state = "TURN_180"
