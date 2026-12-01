# Autonomous Ice Resurfacing Robot

**Development Release 0.1.0**

An autonomous ice resurfacing robot simulation developed using Webots R2025a, Python and ROS 2 Jazzy.

The project focuses on autonomous navigation, rink coverage, LiDAR-based obstacle detection and safe robot operation in a simulated ice hockey rink environment.

## Project Overview

The project implements a simulated autonomous ice resurfacing robot operating in a custom ice hockey rink environment.

### Current Features

- Custom robot model implemented as a Webots PROTO.
- Simulated ice hockey rink with rounded boundaries.
- Autonomous robot movement and rink coverage.
- LiDAR-based obstacle detection.
- Obstacle-aware stopping behavior.
- Dynamic obstacle management using a Webots Supervisor controller.
- ROS 2 obstacle perception package.

## Technologies

| Technology | Purpose |
|---|---|
| Webots R2025a | Robot simulation |
| Python | Robot controllers and supporting tools |
| ROS 2 Jazzy | Robotics middleware and perception |
| Docker | Containerized development environment |
| LiDAR | Distance measurement and obstacle detection |

## Repository Structure

```text
Autonomous-Ice-Resurfacing-Robot/
├── controllers/
│   ├── ice_resurfacing_controller/
│   └── obstacle_manager/
├── protos/
│   └── IceResurfacingRobot.proto
├── worlds/
│   └── hockey_rink_rounded.wbt
├── src/
│   └── ice_resurfacing_perception/
├── tools/
│   └── generate_curved_boards.py
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Requirements

- Webots R2025a
- Docker Desktop with Docker Compose
- Windows, Linux or another supported development environment
- Python support for Webots controllers

ROS 2 Jazzy is provided through the Docker development environment.

## Getting Started

### 1. Run the Webots Simulation

1. Install Webots R2025a.
2. Open the project world file:

   `worlds/hockey_rink_rounded.wbt`

3. Start the simulation using the Webots simulation controls.

The simulation uses the robot model defined in `protos/IceResurfacingRobot.proto` and the controllers provided in the `controllers/` directory.

### 2. Start the ROS 2 Development Environment

Open a terminal in the project root directory and build and start the Docker environment:

```bash
docker compose up --build -d
```

Open a shell inside the running container:

```bash
docker compose exec ros2 bash
```

The ROS 2 workspace is located at `/ros2_ws`.

### 3. Build the ROS 2 Package

Inside the Docker container, run:

```bash
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
```

After a successful build, source the workspace:

```bash
source install/setup.bash
```

## ROS 2 Perception

The repository includes a ROS 2 package named `ice_resurfacing_perception`.

The package contains a LiDAR-based obstacle detection component that processes laser scan data.

The ROS 2 perception package is currently maintained as a separate project component. Its runtime integration with the Webots simulation remains subject to further development and validation.

## Development Status

**Version:** 0.1.0

**Release type:** Development release

**Simulation platform:** Webots R2025a

This release represents a development snapshot of the project. Further development will focus on autonomy, perception, system integration, testing and documentation.

## License

This project is published without an open-source license.

All rights to the source code and project materials are reserved by the copyright holder. No license or permission to use, modify or redistribute the project is granted by publication of this repository.