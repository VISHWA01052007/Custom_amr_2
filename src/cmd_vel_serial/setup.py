from setuptools import find_packages, setup

package_name = 'cmd_vel_serial'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name],
        ),
        (
            'share/' + package_name,
            ['package.xml'],
        ),
    ],
    install_requires=[
        'setuptools',
        'pyserial',
    ],
    zip_safe=True,
    maintainer='nova',
    maintainer_email='nova@todo.todo',
    description='Unified serial interface node for differential drive AMR',
    license='Apache License 2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'unified_serial_node = cmd_vel_serial.unified_serial_node:main',
            'ps5_teleop = cmd_vel_serial.ps5_teleop:main',
            'amr_gui = cmd_vel_serial.amr_gui:main',
        ],
    },
)