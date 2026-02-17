from setuptools import find_packages, setup

package_name = 'perception_pipeline'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/perception_pipeline/launch', ['launch/full_pipeline.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='yash',
    maintainer_email='koyaneniyaswanth@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'detection_simulator = perception_pipeline.detection_simulator_node:main',
            'tracker_node = perception_pipeline.tracker_node:main',
            'spatial_reasoning_node = perception_pipeline.spatial_reasoning_node:main',
            'event_intelligence_node = perception_pipeline.event_intelligence_node:main',
        ],
    },
)
