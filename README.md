# 🤖 Custom AMR - ROS 2 Autonomous Mobile Robot

A complete **ROS 2 Autonomous Mobile Robot (AMR)** workspace featuring robot description, LiDAR integration, SLAM mapping, localization, and autonomous navigation using the Navigation2 (Nav2) stack.

This project provides an end-to-end software stack for a differential drive AMR, supporting both map creation and autonomous navigation in indoor environments.

---

## 🚀 Features

* Differential Drive Mobile Robot
* ROS 2 Based Architecture
* URDF Robot Description
* TF Tree Configuration
* LiDAR Integration (SLLIDAR)
* SLAM Mapping
* Map Saving & Loading
* AMCL Localization
* Nav2 Autonomous Navigation
* Obstacle Avoidance
* Custom Robot Bringup Package
* Serial Communication between ROS 2 and Microcontroller
* Teleoperation Support
* Real Robot Deployment

---

## 📂 Workspace Structure

```
custom_amr/
│
├── src/
│   ├── cmd_vel_serial/
│   │   ├── Serial communication node
│   │   └── PS5 Teleoperation
│   │
│   ├── robot_bringup/
│   │   └── Launch files for robot startup
│   │
│   ├── robot_description/
│   │   ├── URDF
│   │   ├── Maps
│   │   ├── SLAM Configuration
│   │   └── Launch Files
│   │
│   └── sllidar_ros2/
│       └── LiDAR Driver
│
├── build/
├── install/
└── log/
```

> **Note:** The `build`, `install`, and `log` directories are generated automatically by Colcon and are excluded from version control.

---

## 🛠 Hardware Used

* Differential Drive Robot
* Raspberry Pi / Ubuntu PC
* SLLIDAR A2M8
* Wheel Encoders
* Motor Driver
* Microcontroller (Arduino/ESP32)
* Battery Pack

---

## 💻 Software Stack

* Ubuntu 22.04
* ROS 2 Humble
* Navigation2 (Nav2)
* SLAM Toolbox
* RViz2
* TF2
* URDF
* Colcon
* Python
* C++

---

## 📦 Packages Included

### robot_description

Contains:

* Robot URDF
* Maps
* SLAM Parameters
* Robot Launch Files

---

### robot_bringup

Responsible for:

* Launching robot nodes
* Starting navigation stack
* Robot initialization

---

### cmd_vel_serial

Provides:

* Serial communication
* Velocity command interface
* PS5 Teleoperation

---

### sllidar_ros2

Official ROS 2 driver for the SLLIDAR sensor.

---

# Installation

Clone the repository inside your ROS 2 workspace.

```bash
cd ~/ros2_ws/src

git clone https://github.com/VISHWA01052007/Custom_amr_2.git
```

Build the workspace.

```bash
cd ~/ros2_ws

colcon build --symlink-install
```

Source the workspace.

```bash
source install/setup.bash
```

---

# SLAM Mapping

Launch the robot.

```bash
ros2 launch robot_bringup bringup.launch.py
```

Start SLAM.

```bash
ros2 launch slam_toolbox online_async_launch.py
```

Drive the robot and create the map.

Save the generated map.

```bash
ros2 run nav2_map_server map_saver_cli -f my_map
```

---

# Localization

Launch localization using an existing map.

```bash
ros2 launch nav2_bringup localization_launch.py
```

---

# Autonomous Navigation

Launch the Navigation2 stack.

```bash
ros2 launch nav2_bringup navigation_launch.py
```

Open RViz2 and set the initial pose.

Use the **2D Goal Pose** tool to command the robot to autonomously navigate to any location on the map.

---

# Robot Architecture

```
LiDAR
   │
   ▼
ROS 2
   │
   ▼
SLAM Toolbox
   │
   ▼
Map
   │
   ▼
AMCL Localization
   │
   ▼
Nav2 Planner
   │
   ▼
Controller
   │
   ▼
cmd_vel
   │
   ▼
Serial Node
   │
   ▼
Microcontroller
   │
   ▼
Motor Driver
   │
   ▼
Motors
```

---

# Future Improvements

* Dynamic Obstacle Avoidance
* Multi-Robot Navigation
* AprilTag-Based Localization
* Autonomous Docking
* Web Dashboard
* Remote Monitoring
* Path Optimization

---

# Author

**Vishwa G S**

Mechatronics Engineering Student

Robotics | ROS 2 | Autonomous Mobile Robots | Embedded Systems | Computer Vision

GitHub: https://github.com/VISHWA01052007

---

## License

This project is released for educational and research purposes.
