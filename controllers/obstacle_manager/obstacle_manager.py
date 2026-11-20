
import random

from controller import Supervisor


# Webots Supervisor
supervisor = Supervisor()

time_step = int(supervisor.getBasicTimeStep())

# Esteiden Webots DEF-nimet
obstacle_names = ["OBSTACLE_1", "OBSTACLE_2"]

# Esteiden sallittu sijoitusalue (x, z)
X_MIN = -20.0
X_MAX = 20.0
Z_MIN = -10.0
Z_MAX = 10.0

# Esteiden vähimmäisetäisyys toisistaan
MIN_DISTANCE = 8.0

# Esteiden korkeus
OBSTACLE_HEIGHT = 0.25

# Satunnaislukugeneraattori
rng = random.Random()

# Haetaan esteet Webots-maailmasta
obstacles = {}

for name in obstacle_names:
    node = supervisor.getFromDef(name)

    if node is None:
        raise RuntimeError(
            f"Obstacle not found in Webots world: {name}"
        )

    obstacles[name] = node


def generate_positions():
    """Arpoo esteille kaksi riittävän kaukana toisistaan olevaa paikkaa."""

    while True:
        positions = []

        for _ in range(2):
            x = rng.uniform(X_MIN, X_MAX)
            z = rng.uniform(Z_MIN, Z_MAX)
            positions.append((x, z))

        x1, z1 = positions[0]
        x2, z2 = positions[1]

        distance = ((x2 - x1) ** 2 + (z2 - z1) ** 2) ** 0.5

        if distance >= MIN_DISTANCE:
            return positions


# Arvotaan esteiden sijainnit käynnistyksen yhteydessä
positions = generate_positions()

for name, (x, z) in zip(obstacle_names, positions):
    node = obstacles[name]
    translation_field = node.getField("translation")

    translation_field.setSFVec3f([
        x,
        OBSTACLE_HEIGHT,
        z
    ])

    print(
        f"{name} sijoitettu sijaintiin "
        f"x={x:.2f}, z={z:.2f}"
    )

print("Obstacle randomization completed.")

# Supervisor pysyy käynnissä simulaation ajan
while supervisor.step(time_step) != -1:
    pass
