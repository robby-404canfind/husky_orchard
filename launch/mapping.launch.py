from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def start(context):
    share = Path(get_package_share_directory("husky_orchard"))
    mola = Path(get_package_share_directory("mola_lidar_odometry"))
    mapping = LaunchConfiguration("mode").perform(context) == "map"
    args = {"lidar_topic_name": "/velodyne/velodyne/points", "use_sim_time": "True",
            "use_rviz": "False", "use_mola_gui": "False", "use_state_estimator": "False",
            "forward_ros_tf_odom_to_mola": "False", "publish_localization_following_rep105": "False",
            "generate_simplemap": str(mapping), "start_mapping_enabled": str(mapping),
            "start_active": str(mapping)}
    return [
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(mola / "ros2-launchs/ros2-lidar-odometry.launch.py")),
                                 launch_arguments=args.items()),
        Node(package="rviz2", executable="rviz2", arguments=["-d", str(share / "config/orchard.rviz")],
             parameters=[{"use_sim_time": True}], condition=IfCondition(LaunchConfiguration("rviz"))),
    ]


def generate_launch_description():
    return LaunchDescription([DeclareLaunchArgument("mode", default_value="map", choices=["map", "localize"]),
                             DeclareLaunchArgument("rviz", default_value="true", choices=["true", "false"]),
                             OpaqueFunction(function=start)])
