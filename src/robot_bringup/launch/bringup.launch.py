# from launch import LaunchDescription
# from launch.actions import TimerAction, IncludeLaunchDescription
# from launch.launch_description_sources import PythonLaunchDescriptionSource
# from launch_ros.actions import Node
# from ament_index_python.packages import get_package_share_directory
# import os


# def generate_launch_description():

#     joy_node = Node(
#         package='joy',
#         executable='joy_node',
#         output='screen'
#     )

#     ps5_teleop = Node(
#         package='cmd_vel_serial',
#         executable='ps5_teleop',
#         output='screen'
#     )

#     lidar_launch = IncludeLaunchDescription(
#     PythonLaunchDescriptionSource(
#         os.path.join(
#             get_package_share_directory('sllidar_ros2'),
#             'launch',
#             'sllidar_a2m8_launch.py'
#         )
#     )
# )

#     return LaunchDescription([

#         # Start joystick immediately
#         joy_node,

#         # Start teleop after 2 seconds
#         TimerAction(
#             period=2.0,
#             actions=[ps5_teleop]
#         ),

#         # Start lidar after 4 seconds
#         TimerAction(
#             period=4.0,
#             actions=[lidar_launch]
#         )
#     ])