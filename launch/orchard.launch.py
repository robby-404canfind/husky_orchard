import os
from pathlib import Path
import shlex

import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def start(context):
    share = Path(get_package_share_directory("husky_orchard"))
    assets = Path(LaunchConfiguration("assets").perform(context)).expanduser().resolve()
    if not (assets / "revisions.json").is_file():
        raise RuntimeError("Run tools/prepare_assets.py as described in the README.")
    description = xacro.process_file(str(share / "urdf/husky.urdf.xacro"),
                                     mappings={"assets": str(assets)}).toxml()
    gz = Path(get_package_share_directory("ros_gz_sim"))
    args = ["-r", str(share / "worlds/orchard.sdf")]
    if LaunchConfiguration("gui").perform(context) == "false":
        args[:0] = ["-s", "--headless-rendering"]
    resources = os.pathsep.join(filter(None, [str(assets / "world"), os.getenv("GZ_SIM_RESOURCE_PATH")]))
    return [
        SetEnvironmentVariable("GZ_SIM_RESOURCE_PATH", resources),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(gz / "launch/gz_sim.launch.py")),
            launch_arguments={"gz_args": shlex.join(args), "on_exit_shutdown": "true"}.items()),
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"use_sim_time": True, "robot_description": ParameterValue(description, value_type=str)}]),
        Node(package="ros_gz_sim", executable="create", arguments=["-world", "orchard", "-name", "husky",
             "-topic", "/robot_description", "-x", "3", "-y", "4.3", "-z", "0.45"]),
        Node(package="controller_manager", executable="spawner", arguments=["joint_state_broadcaster",
             "husky_velocity_controller", "-p", str(share / "config/control.yaml"),
             "--controller-manager-timeout", "90"], output="screen"),
        Node(package="ros_gz_bridge", executable="parameter_bridge",
             arguments=["/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
                        "/velodyne/velodyne/points@sensor_msgs/msg/PointCloud2[gz.msgs.PointCloudPacked"]),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true", choices=["true", "false"]),
        DeclareLaunchArgument("assets", default_value=str(Path.home() / ".local/share/husky_orchard")),
        OpaqueFunction(function=start),
    ])
