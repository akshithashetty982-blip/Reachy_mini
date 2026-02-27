import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    pkg_share = get_package_share_directory('reachy_mini_description')
    
    # Paths to files
    default_model_path = os.path.join(pkg_share, 'urdf', 'reachy_mini.urdf.xacro')
    # Use a default RViz config if you saved one, otherwise it opens blank
    default_rviz_config_path = os.path.join(pkg_share, 'rviz', 'display.rviz')

    # 1. Robot State Publisher (The URDF Processor)
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': Command(['xacro ', LaunchConfiguration('model')])}]
    )

    # 2. Gazebo Harmonic (The Physics Engine)
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')]),
        launch_arguments={'gz_args': 'empty.sdf -r'}.items(),
    )

    # 3. Spawn the Robot in Gazebo
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description', '-name', 'reachy_mini', '-z', '0.1'],
        output='screen'
    )

    # 4. RViz2 (The Visualization Tool)
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', default_rviz_config_path] if os.path.exists(default_rviz_config_path) else [],
        output='screen'
    )

    # 5. The Parameter Bridge (The Translator)
    # This allows ROS2 to see the clock and joint states from Gazebo
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
            '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V'
        ],
        output='screen'
    )

    return LaunchDescription([
        DeclareLaunchArgument(name='model', default_value=default_model_path),
        robot_state_publisher_node,
        gazebo,
        spawn_entity,
        rviz_node,
        bridge
    ])