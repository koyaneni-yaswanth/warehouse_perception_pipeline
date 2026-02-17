# Warehouse Perception & Intelligence Pipeline (ROS2)

## Overview
This project implements a modular perception pipeline for a mobile robot using ROS2.

Pipeline:
Detection Simulator → Multi-Object Tracker → Spatial Reasoning → Event Intelligence

## Features
- Imperfect detection simulation
- Deterministic IoU tracking
- Pinhole camera distance estimation
- Event-level intelligence (zone entry, closest object, alerts)

## Requirements
ROS2 Humble
Python 3.10
numpy

## Build

cd sarkar_ws
colcon build
source install/setup.bash

## Run Full Pipeline

ros2 launch perception_pipeline full_pipeline.launch.py

## Topics

/detections  
/tracks  
/spatial_tracks  
/events

# warehouse_perception_pipeline
