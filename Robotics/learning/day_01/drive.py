"""Drive a simulated turtle until it reaches a chosen x coordinate."""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

TARGET_X = 8.0
SPEED = 1.0


class TurtleDriver(Node):
    def __init__(self):
        super().__init__('turtle_driver')
        self.commands = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.create_subscription(Pose, '/turtle1/pose', self.on_pose, 10)
        self.stopped = False

    def on_pose(self, pose):
        # A freshly reset turtle faces along the positive x axis.
        command = Twist()
        if pose.x < TARGET_X:
            command.linear.x = SPEED
            self.stopped = False
        elif not self.stopped:
            self.get_logger().info(f'Stopped at x = {pose.x:.3f}')
            self.stopped = True
        # A default Twist has zero speed. Send it explicitly at the goal.
        self.commands.publish(command)


def main():
    rclpy.init()
    driver = TurtleDriver()
    try:
        rclpy.spin(driver)
    except KeyboardInterrupt:
        pass
    finally:
        driver.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
