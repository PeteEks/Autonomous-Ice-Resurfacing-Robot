
import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool


class ObstacleDetector(Node):

    def __init__(self):
        super().__init__('obstacle_detector')

        # Este havaitaan, kun etäisyys on enintään 1 metri.
        self.detection_distance = 1.0

        # Kuinka laajalta etusektorilta havaintoja tarkastellaan.
        self.front_sector_degrees = 30.0

        self.scan_subscriber = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )

        self.obstacle_publisher = self.create_publisher(
            Bool,
            '/obstacle_detected',
            10
        )

        self.get_logger().info(
            'LiDAR obstacle detector started.'
        )

    def scan_callback(self, msg):

        obstacle_detected = False

        sector_limit = math.radians(
            self.front_sector_degrees
        )

        for index, distance in enumerate(msg.ranges):

            angle = msg.angle_min + index * msg.angle_increment

            # Tarkastellaan vain robotin etupuolta.
            if abs(angle) > sector_limit:
                continue

            # Ohitetaan virheelliset LiDAR-mittaukset.
            if not math.isfinite(distance):
                continue

            if distance <= 0.0:
                continue

            # Este havaittu yhden metrin sisällä.
            if distance <= self.detection_distance:
                obstacle_detected = True
                break

        result = Bool()
        result.data = obstacle_detected

        self.obstacle_publisher.publish(result)


def main(args=None):

    rclpy.init(args=args)

    node = ObstacleDetector()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
