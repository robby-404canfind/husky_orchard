# Husky in the orchard

Drive a Clearpath Husky A200 between the tree rows, build a 3D map from the HDL-32E and locate the robot in that map. Tested with Ubuntu 26.04, ROS 2 Lyrical and Gazebo Jetty.

![The Husky in Gazebo beside its 3D orchard map in RViz.](images/orchard.png)

## Install

Open a terminal with Ctrl+Alt+T. With ROS 2 Lyrical installed, run:

```bash
source /opt/ros/lyrical/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/robby-404canfind/husky_orchard.git
cd ~/ros2_ws
rosdep install --from-paths src/husky_orchard --ignore-src -r -y
colcon build --symlink-install --packages-select husky_orchard
source install/setup.bash
python3 src/husky_orchard/tools/prepare_assets.py
```

The last command downloads the pinned meshes once. In **each** terminal for this exercise, source your workspace and select the same middleware and discovery range:

```bash
source ~/ros2_ws/install/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
```

## Part 5 Ch01-02 and Ch01-03 · Start the robot and inspect the sensor

```bash
ros2 launch husky_orchard orchard.launch.py
```

Wait for both controllers to activate. Right-click the robot in Gazebo and choose **Move To**. In another terminal check the controllers and point cloud:

```bash
ros2 control list_controllers
ros2 topic echo /velodyne/velodyne/points --field height --once
```

## Part 5 Ch01-04 · Build and reuse a map

Leave Gazebo running. Open a terminal in a folder where MOLA can write its session output, then launch mapping:

```bash
mkdir -p ~/orchard_maps
cd ~/orchard_maps
ros2 launch husky_orchard mapping.launch.py
```

RViz displays the stored points in color and the live scan in white. In another terminal start the keyboard controller. Click its terminal, press **i** to go forward between two rows, use **j** or **l** to turn, and press **k** to stop.

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r cmd_vel:=/husky_velocity_controller/cmd_vel
```

Once you can see more than one tree in the map, save it. Pick a new basename for each run. Keep the resulting .mm and .simplemap files together.

```bash
ros2 service call /map_save mola_msgs/srv/MapSave "{map_path: '$HOME/orchard_maps/orchard'}"
```

Press Ctrl+C in the **mapping** terminal and leave Gazebo running. Start localization there:

```bash
ros2 launch husky_orchard mapping.launch.py mode:=localize
```

Load your map from a second terminal:

```bash
ros2 service call /map_load mola_msgs/srv/MapLoad "{map_path: '$HOME/orchard_maps/orchard'}"
```

In RViz, choose **2D Pose Estimate** and drag from the robot's approximate position in its heading direction. Then activate localization:

```bash
ros2 service call /mola_runtime_param_set mola_msgs/srv/MolaRuntimeParamSet "{parameters: 'mola::LidarOdometry:lidar_odom: {active: true}'}"
```

Drive a short distance and watch the live scan stay aligned with the tree rows. Finish by stopping the keyboard controller, mapping and simulation terminals with Ctrl+C. [Model and world credits](ATTRIBUTION.md)
