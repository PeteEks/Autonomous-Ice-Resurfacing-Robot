FROM osrf/ros:jazzy-desktop

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    python3-colcon-common-extensions \
    python3-pytest \
    ros-jazzy-webots-ros2 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ros2_ws

CMD ["bash"]
