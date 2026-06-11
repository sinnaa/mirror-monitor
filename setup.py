"""
Setup configuration for mirror_monitor package.
Part A (Sina)
"""

from setuptools import setup, find_packages

with open('requirements.txt') as f:
    requirements = f.read().splitlines()

setup(
    name='mirror_monitor',
    version='1.0.0',
    description='Package Mirror Monitoring & Performance Measurement System',
    author='SE Lab Team',
    packages=find_packages(),
    install_requires=requirements,
    entry_points={
        'console_scripts': [
            'mirror-monitor=mirror_monitor.cli:main',
        ],
    },
    python_requires='>=3.8',
    include_package_data=True,
    package_data={
        'mirror_monitor': ['config/*.json'],
    },
)
