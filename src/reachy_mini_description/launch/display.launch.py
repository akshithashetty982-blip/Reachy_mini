import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    pkg_share = get_package_share_directory('reachy_mini_description')
    default_model_path = os.path.join(pkg_share, 'urdf', 'reachy_mini.urdf.xacro')

    return LaunchDescription([
        DeclareLaunchArgument(name='model', default_value=default_model_path, description='Path to robot urdf file'),
        
        # 1. Process XACRO to URDF and publish /robot_description
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': Command(['xacro ', LaunchConfiguration('model')])}]
        ),

        # 2. Open the GUI Sliders for the 6 legs and torso
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui'
        ),

        # 3. Open RViz
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen'
        )
    ])