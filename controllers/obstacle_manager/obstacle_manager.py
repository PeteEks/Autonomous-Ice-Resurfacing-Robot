import math
import random
from controller import Supervisor

supervisor = Supervisor()
time_step = int(supervisor.getBasicTimeStep())
dt_s = time_step / 1000.0

obstacle_names = ["OBSTACLE_1", "OBSTACLE_2"]
robot_name = "ICE_ROBOT"

X_MIN = -20.0
X_MAX = 20.0
Z_MIN = -8.0
Z_MAX = 8.0
MIN_DIST_FROM_ROBOT = 6.0
MIN_DIST_BETWEEN_OBS = 4.0

OBSTACLE_HEIGHT = 0.25
ENCOUNTER_DIST_THRESHOLD = 3.0
RELOCATE_AFTER_S = 0.0

# Jäänhoitojäljen asetukset (selvästi erottuva vaaleansininen jään pinnalla)
TRAIL_STEP_DIST = 0.30          # Piirtoväli (m)
TRAIL_WIDTH_Z = 2.25             # Jäljen leveys (m)
TRAIL_LENGTH_X = 0.55           # Yhden palan pituus (m)
TRAIL_Y_OFFSET = 0.008          # Hieman jään yläpinnan yläpuolella, ettei jää alle
TRAIL_MAX_SEGMENTS = 4000
TRAIL_COLOR = "0.55 0.84 1.0"   # Selkeä vaaleansininen RGB
TRAIL_TRANSPARENCY = 0.15

rng = random.Random()

obstacles = {}
translation_fields = {}
for name in obstacle_names:
    node = supervisor.getFromDef(name)
    if node is None:
        raise RuntimeError(f"Obstacle not found in Webots world: {name}")
    obstacles[name] = node
    translation_fields[name] = node.getField("translation")

robot_node = supervisor.getFromDef(robot_name)
if robot_node is None:
    raise RuntimeError(f"Robot not found in Webots world: {robot_name}")

root_children = supervisor.getRoot().getField("children")


def spawn_ice_trail(x: float, z: float, yaw: float, idx: int):
    vrml = (
        f"DEF ICE_TRAIL_{idx} Transform {{ "
        f"translation {x:.3f} {TRAIL_Y_OFFSET:.3f} {z:.3f} "
        f"rotation 0 1 0 {yaw:.4f} "
        f"children [ "
        f"Shape {{ "
        f"appearance PBRAppearance {{ "
        f"baseColor {TRAIL_COLOR} "
        f"roughness 0.2 "
        f"metalness 0.0 "
        f"transparency {TRAIL_TRANSPARENCY} "
        f"}} "
        f"geometry Box {{ size {TRAIL_LENGTH_X} 0.003 {TRAIL_WIDTH_Z} }} "
        f"}} "
        f"] "
        f"}}"
    )
    root_children.importMFNodeFromString(-1, vrml)


def pick_new_position(moving_name, robot_pos):
    other_name = "OBSTACLE_2" if moving_name == "OBSTACLE_1" else "OBSTACLE_1"
    other_pos = translation_fields[other_name].getSFVec3f()

    for _ in range(200):
        x = rng.uniform(X_MIN, X_MAX)
        z = rng.uniform(Z_MIN, Z_MAX)
        d_robot = math.hypot(x - robot_pos[0], z - robot_pos[2])
        d_other = math.hypot(x - other_pos[0], z - other_pos[2])
        if d_robot >= MIN_DIST_FROM_ROBOT and d_other >= MIN_DIST_BETWEEN_OBS:
            return x, z

    fallback_z = -6.0 if robot_pos[2] >= 0.0 else 6.0
    fallback_x = 0.0 if abs(robot_pos[0]) > 5.0 else 12.0
    return fallback_x, fallback_z


initial_positions = [
    (-10.0, 0.0),
    (10.0, 0.0),
]

encounter_timers = {name: 0.0 for name in obstacle_names}
relocate_cooldowns = {name: 0.0 for name in obstacle_names}

for name, (x, z) in zip(obstacle_names, initial_positions):
    field = translation_fields[name]
    field.setSFVec3f([x, OBSTACLE_HEIGHT, z])

print("Obstacle placement & ice trail drawing started.")

step_counter = 0
last_trail_x = None
last_trail_z = None
trail_count = 0

while supervisor.step(time_step) != -1:
    step_counter += 1
    r_pos = robot_node.getPosition()

    if last_trail_x is None:
        last_trail_x, last_trail_z = r_pos[0], r_pos[2]
        spawn_ice_trail(last_trail_x, last_trail_z, 0.0, trail_count)
        trail_count += 1
    else:
        dx = r_pos[0] - last_trail_x
        dz = r_pos[2] - last_trail_z
        dist_moved = math.hypot(dx, dz)
        if dist_moved >= TRAIL_STEP_DIST and trail_count < TRAIL_MAX_SEGMENTS:
            yaw = math.atan2(-dz, dx)
            spawn_ice_trail(r_pos[0], r_pos[2], yaw, trail_count)
            last_trail_x, last_trail_z = r_pos[0], r_pos[2]
            trail_count += 1
            if trail_count % 25 == 0:
                print(f"[ICE TRAIL] Piirretty {trail_count} j?lkipalaa (x={r_pos[0]:.2f}, z={r_pos[2]:.2f}).")

    for name in obstacle_names:
        if relocate_cooldowns[name] > 0.0:
            relocate_cooldowns[name] = max(0.0, relocate_cooldowns[name] - dt_s)
            continue

        o_pos = translation_fields[name].getSFVec3f()
        dist_xz = math.hypot(r_pos[0] - o_pos[0], r_pos[2] - o_pos[2])

        if dist_xz <= 3.1:
            new_x, new_z = pick_new_position(name, r_pos)
            translation_fields[name].setSFVec3f([new_x, OBSTACLE_HEIGHT, new_z])
            relocate_cooldowns[name] = 3.0
            print(
                f"[OBSTACLE MOVED] {name} siirretty sijaintiin "
                f"x={new_x:.2f}, y={OBSTACLE_HEIGHT:.2f}, z={new_z:.2f} (dist={dist_xz:.2f}m)."
            )
