#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from sensor_msgs.msg import Joy
from geometry_msgs.msg import Twist


class PS5Teleop(Node):

    # ==================================================
    # USER SETTINGS
    # ==================================================

    MAX_LINEAR_VEL = 0.05      # m/s
    MAX_ANGULAR_VEL = 0.49     # rad/s

    LINEAR_ACCEL = 0.003
    LINEAR_DECEL = 0.008

    CONTROL_RATE = 20.0

    JOY_TIMEOUT = 0.5

    # ==================================================
    # PS5 MAPPING (COMMON LINUX MAPPING)
    # ==================================================

    DPAD_LR_AXIS = 6
    DPAD_UD_AXIS = 7

    SQUARE_BUTTON = 0

    # ==================================================

    def __init__(self):

        super().__init__('ps5_teleop')

        self.cmd_pub = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

        self.create_subscription(
            Joy,
            '/joy',
            self.joy_callback,
            10
        )

        self.timer = self.create_timer(
            1.0 / self.CONTROL_RATE,
            self.control_loop
        )

        self.target_linear = 0.0
        self.target_angular = 0.0

        self.current_linear = 0.0
        self.current_angular = 0.0

        self.last_joy_time = self.get_clock().now()

        self.emergency_stop = False

        self.get_logger().info("PS5 D-Pad Teleop Started")

    def joy_callback(self, msg):

        self.last_joy_time = self.get_clock().now()

        # ==========================
        # EMERGENCY STOP
        # ==========================

        if msg.buttons[self.SQUARE_BUTTON]:

            self.emergency_stop = True

            self.target_linear = 0.0
            self.target_angular = 0.0

            self.current_linear = 0.0
            self.current_angular = 0.0

            self.publish_stop()

            return

        self.emergency_stop = False

        dpad_ud = msg.axes[self.DPAD_UD_AXIS]
        dpad_lr = msg.axes[self.DPAD_LR_AXIS]

        # ==========================
        # LINEAR
        # ==========================

        if dpad_ud > 0.5:
            self.target_linear = self.MAX_LINEAR_VEL

        elif dpad_ud < -0.5:
            self.target_linear = -self.MAX_LINEAR_VEL

        else:
            self.target_linear = 0.0

        # ==========================
        # ANGULAR
        # LEFT = +
        # RIGHT = -
        # ==========================

        if dpad_lr > 0.5:
            self.target_angular = self.MAX_ANGULAR_VEL

        elif dpad_lr < -0.5:
            self.target_angular = -self.MAX_ANGULAR_VEL

        else:
            self.target_angular = 0.0

    def ramp(self, current, target, accel, decel):

        if current == target:
            return current

        increasing_speed = abs(target) > abs(current)

        step = accel if increasing_speed else decel

        if current < target:

            current += step

            if current > target:
                current = target

        elif current > target:

            current -= step

            if current < target:
                current = target

        return current

    def publish_stop(self):

        cmd = Twist()

        cmd.linear.x = 0.0
        cmd.angular.z = 0.0

        self.cmd_pub.publish(cmd)

    def control_loop(self):

        if self.emergency_stop:
            self.publish_stop()
            return

        now = self.get_clock().now()

        timeout = (
            now - self.last_joy_time
        ).nanoseconds / 1e9

        if timeout > self.JOY_TIMEOUT:

            self.target_linear = 0.0
            self.target_angular = 0.0

        # Smooth linear acceleration/deceleration
        self.current_linear = self.ramp(
            self.current_linear,
            self.target_linear,
            self.LINEAR_ACCEL,
            self.LINEAR_DECEL
        )

        # Instant angular response
        self.current_angular = self.target_angular

        cmd = Twist()

        cmd.linear.x = self.current_linear
        cmd.angular.z = self.current_angular

        self.cmd_pub.publish(cmd)

    def stop_robot(self):

        self.publish_stop()


def main(args=None):

    rclpy.init(args=args)

    node = PS5Teleop()

    try:

        rclpy.spin(node)

    except KeyboardInterrupt:

        pass

    finally:

        node.stop_robot()

        node.destroy_node()

        rclpy.shutdown()


if __name__ == '__main__':
    main()