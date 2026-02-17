from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    return LaunchDescription([

        Node(
            package='perception_pipeline',
            executable='detection_simulator',
            name='detection_simulator',
            output='screen'
        ),

        Node(
            package='perception_pipeline',
            executable='tracker_node',
            name='tracker_node',
            output='screen'
        ),

        Node(
            package='perception_pipeline',
            executable='spatial_reasoning_node',
            name='spatial_reasoning_node',
            output='screen'
        ),

        Node(
            package='perception_pipeline',
            executable='event_intelligence_node',
            name='event_intelligence_node',
            output='screen'
        ),
    ])
