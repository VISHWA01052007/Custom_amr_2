#!/usr/bin/env python3

"""
============================================================
 UNIFIED SERIAL NODE — FIXED VERSION
============================================================

FEATURES:
- Correct differential drive odometry
- Correct encoder sign handling
- Correct serial parsing
- Stable TF publishing
- SLAM Toolbox compatible

ARDUINO SERIAL FORMAT:
wl,wr,accx,accy,accz,gx,gy,gz,qx,qy,qz,qw

ONLY wl and wr used currently
============================================================
"""

import rclpy
from rclpy.node import Node

from rclpy.qos import QoSProfile
from rclpy.qos import ReliabilityPolicy
from rclpy.qos import HistoryPolicy

import serial
import math
import time

from geometry_msgs.msg import Twist
from geometry_msgs.msg import TransformStamped

from nav_msgs.msg import Odometry
from sensor_msgs.msg import JointState

from tf2_ros import TransformBroadcaster


# ============================================================
# ROBOT PARAMETERS
# ============================================================

WHEEL_RADIUS = 0.06
WHEEL_BASE   = 0.41

# ============================================================
# SERIAL SETTINGS
# ============================================================

SERIAL_PORT = '/dev/serial/by-id/usb-Arduino__www.arduino.cc__0042_85935333337351F0C2B1-if00'

BAUD_RATE = 115200

SERIAL_TIMEOUT = 0.1

LOOP_HZ = 50
CMD_SEND_HZ = 50

# ============================================================
# COVARIANCE
# ============================================================

ODOM_POSE_COV = [
    1e-3, 0.0, 0.0, 0.0, 0.0, 0.0,
    0.0, 1e-3, 0.0, 0.0, 0.0, 0.0,
    0.0, 0.0, 1e6, 0.0, 0.0, 0.0,
    0.0, 0.0, 0.0, 1e6, 0.0, 0.0,
    0.0, 0.0, 0.0, 0.0, 1e6, 0.0,
    0.0, 0.0, 0.0, 0.0, 0.0, 1e-2
]

ODOM_TWIST_COV = [
    1e-3, 0.0, 0.0, 0.0, 0.0, 0.0,
    0.0, 1e6, 0.0, 0.0, 0.0, 0.0,
    0.0, 0.0, 1e6, 0.0, 0.0, 0.0,
    0.0, 0.0, 0.0, 1e6, 0.0, 0.0,
    0.0, 0.0, 0.0, 0.0, 1e6, 0.0,
    0.0, 0.0, 0.0, 0.0, 0.0, 1e-2
]


class UnifiedSerialNode(Node):

    def __init__(self):

        super().__init__('unified_serial_node')

        # ====================================================
        # SERIAL
        # ====================================================

        self.get_logger().info(
            f'Opening serial port: {SERIAL_PORT}'
        )

        self.ser = serial.Serial(
            SERIAL_PORT,
            BAUD_RATE,
            timeout=SERIAL_TIMEOUT
        )

        time.sleep(2.0)

        self.ser.reset_input_buffer()

        self.get_logger().info('Serial connected')

        # ====================================================
        # ROBOT STATE
        # ====================================================

        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0

        self.left_pos = 0.0
        self.right_pos = 0.0

        self.cmd_linear = 0.0
        self.cmd_angular = 0.0

        self.prev_time = self.get_clock().now()

        self.last_send_time = self.get_clock().now()

        self.send_period = 1.0 / CMD_SEND_HZ

        # ====================================================
        # QoS
        # ====================================================

        qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )

        # ====================================================
        # PUBLISHERS
        # ====================================================

        self.odom_pub = self.create_publisher(
            Odometry,
            '/odom',
            qos
        )

        self.joint_pub = self.create_publisher(
            JointState,
            '/joint_states',
            10
        )

        # ====================================================
        # TF
        # ====================================================

        self.tf_broadcaster = TransformBroadcaster(self)

        # ====================================================
        # SUBSCRIBER
        # ====================================================

        self.create_subscription(
            Twist,
            '/cmd_vel',
            self.cmd_callback,
            10
        )

        # ====================================================
        # TIMER
        # ====================================================

        self.create_timer(
            1.0 / LOOP_HZ,
            self.loop
        )

        self.get_logger().info('UnifiedSerialNode READY')

    # ========================================================
    # CMD CALLBACK
    # ========================================================

    def cmd_callback(self, msg):

        self.cmd_linear = msg.linear.x
        self.cmd_angular = msg.angular.z

    # ========================================================
    # MAIN LOOP
    # ========================================================

    def loop(self):

        now = self.get_clock().now()

        # ----------------------------------------------------
        # SEND CMD
        # ----------------------------------------------------

        elapsed_send = (
            now - self.last_send_time
        ).nanoseconds / 1e9

        if elapsed_send >= self.send_period:

            self.send_command()

            self.last_send_time = now

        # ----------------------------------------------------
        # READ SERIAL
        # ----------------------------------------------------

        self.read_serial(now)

    # ========================================================
    # SEND COMMAND
    # ========================================================

    def send_command(self):

        try:

            cmd = f'{self.cmd_linear:.3f},{self.cmd_angular:.3f}\n'

            self.ser.write(cmd.encode('utf-8'))

        except Exception as e:

            self.get_logger().error(
                f'Serial write error: {e}'
            )

    # ========================================================
    # READ SERIAL
    # ========================================================

    def read_serial(self, now):

        if not self.ser.in_waiting:
            return

        try:

            line = self.ser.readline().decode(
                'utf-8',
                errors='ignore'
            ).strip()

        except Exception as e:

            self.get_logger().error(
                f'Serial read error: {e}'
            )

            return

        if not line:
            return

        try:

            vals = [float(v) for v in line.split(',')]

        except:

            return

        # ====================================================
        # NEED AT LEAST wl, wr
        # ====================================================

        if len(vals) < 2:
            return

        # ====================================================
        # ENCODER VALUES
        # ====================================================

        wl = vals[1]
        wr = vals[0]

        # ====================================================
        # DT
        # ====================================================

        dt = (
            now - self.prev_time
        ).nanoseconds / 1e9

        self.prev_time = now

        if dt <= 0.0 or dt > 0.5:
            return

        # ====================================================
        # DIFFERENTIAL DRIVE KINEMATICS
        # ====================================================

        vx = (WHEEL_RADIUS / 2.0) * (wr + wl)

        # CORRECTED EQUATION
        wz = (WHEEL_RADIUS / WHEEL_BASE) * (wr - wl)

        # ====================================================
        # UPDATE THETA FIRST
        # ====================================================

        self.theta += wz * dt

        self.theta = math.atan2(
            math.sin(self.theta),
            math.cos(self.theta)
        )

        # ====================================================
        # UPDATE POSITION
        # ====================================================

        self.x += vx * math.cos(self.theta) * dt

        self.y += vx * math.sin(self.theta) * dt

        # ====================================================
        # JOINT STATES
        # ====================================================

        self.left_pos += wl * dt
        self.right_pos += wr * dt

        stamp = now.to_msg()

        # ====================================================
        # PUBLISH
        # ====================================================

        self.publish_odom(
            stamp,
            vx,
            wz
        )

        self.publish_joint_states(stamp)

        self.broadcast_tf(stamp)

    # ========================================================
    # ODOM
    # ========================================================

    def publish_odom(self, stamp, vx, wz):

        odom = Odometry()

        odom.header.stamp = stamp
        odom.header.frame_id = 'odom'

        odom.child_frame_id = 'base_footprint'

        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.position.z = 0.0

        odom.pose.pose.orientation.x = 0.0
        odom.pose.pose.orientation.y = 0.0

        odom.pose.pose.orientation.z = math.sin(
            self.theta / 2.0
        )

        odom.pose.pose.orientation.w = math.cos(
            self.theta / 2.0
        )

        odom.pose.covariance = ODOM_POSE_COV

        odom.twist.twist.linear.x = vx
        odom.twist.twist.angular.z = wz

        odom.twist.covariance = ODOM_TWIST_COV

        self.odom_pub.publish(odom)

    # ========================================================
    # JOINT STATES
    # ========================================================

    def publish_joint_states(self, stamp):

        js = JointState()

        js.header.stamp = stamp

        js.name = [
            'left_wheel_joint',
            'right_wheel_joint'
        ]

        js.position = [
            self.left_pos,
            self.right_pos
        ]

        self.joint_pub.publish(js)

    # ========================================================
    # TF
    # ========================================================

    def broadcast_tf(self, stamp):

        t = TransformStamped()

        t.header.stamp = stamp

        t.header.frame_id = 'odom'

        t.child_frame_id = 'base_footprint'

        t.transform.translation.x = self.x
        t.transform.translation.y = self.y
        t.transform.translation.z = 0.0

        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0

        t.transform.rotation.z = math.sin(
            self.theta / 2.0
        )

        t.transform.rotation.w = math.cos(
            self.theta / 2.0
        )

        self.tf_broadcaster.sendTransform(t)

    # ========================================================
    # CLEANUP
    # ========================================================

    def destroy_node(self):

        try:

            self.ser.write(b'0.0,0.0\n')

            time.sleep(0.1)

            self.ser.close()

        except:
            pass

        super().destroy_node()


# ============================================================
# MAIN
# ============================================================

def main(args=None):

    rclpy.init(args=args)

    node = UnifiedSerialNode()

    try:

        rclpy.spin(node)

    except KeyboardInterrupt:

        pass

    finally:

        node.destroy_node()

        rclpy.shutdown()


if __name__ == '__main__':

    main()