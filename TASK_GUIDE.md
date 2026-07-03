# ROS Image Pipeline Task Guide

This guide walks you through setting up a complete ROS image processing pipeline with a camera.

## Overview
The goal is to:
1. Get the RealSense camera publishing on ROS
2. Create a ROS node that subscribes to camera images, processes them, and publishes results
3. Visualize the output in rviz
4. Record the data to a rosbag file

## Step 1: Start ROS and Source Setup
Open a terminal and source the ROS setup:
```bash
source /opt/ros/humble/setup.bash
```

Or if you're using the pixi environment:
```bash
pixi shell
source install/local_setup.bash
```

## Step 2: Start the RealSense Camera Node
In a new terminal, start the RealSense camera driver:
```bash
ros2 launch realsense2_camera rs_launch.py
```

**If this fails**, you may need to install the RealSense ROS2 package. Try:
```bash
sudo apt install ros-humble-realsense2-camera
```

## Step 3: Verify Camera Topics are Publishing
In a new terminal, list available topics:
```bash
ros2 topic list
```

You should see something like:
```
/camera/color/image_raw
/camera/depth/image_rect_raw
/camera/color/camera_info
/camera/depth/camera_info
...
```

### Inspect the camera image topic:
```bash
ros2 topic echo /camera/color/image_raw --once
```

To see a live stream of the camera (if you have a display):
```bash
ros2 run image_view image_view image:=/camera/color/image_raw
```

## Step 4: Build the Camera Processing Package
In the root directory of ros_image_pipeline:
```bash
colcon build --packages-select camera_processing_pkg
```

After building, source the setup:
```bash
source install/local_setup.bash
```

## Step 5: Run the Image Processing Node
In a new terminal:
```bash
ros2 run camera_processing_pkg image_node
```

You should see output like:
```
[INFO] Image Processing Node started. Subscribing to /camera/color/image_raw
```

## Step 6: Verify Processed Images are Publishing
In a new terminal, check the processed image topic:
```bash
ros2 topic echo /processed_image --once
```

To visualize the processed image:
```bash
ros2 run image_view image_view image:=/processed_image
```

## Step 7: Visualize in RVIZ
In a new terminal, start rviz:
```bash
ros2 run rviz2 rviz2
```

In the rviz interface:
1. Add an Image display (Add button → Image)
2. Set the Image topic to `/processed_image`
3. You should now see the grayscale processed images from your camera

## Step 8: Record to Rosbag
To record all topics (including camera and processed images):
```bash
ros2 bag record -o my_recording /camera/color/image_raw /processed_image
```

Let this run for 10-30 seconds, then press Ctrl+C to stop.

This will create a directory like `my_recording_0` containing the recorded data.

### Record only specific topics:
```bash
ros2 bag record -o camera_processing_demo /processed_image
```

## Step 9: Play Back the Rosbag
To play back the recorded data:
```bash
ros2 bag play my_recording_0
```

You can then visualize it in rviz or view it with:
```bash
ros2 run image_view image_view image:=/processed_image
```

## Customizing Image Processing

To apply different filters, modify the `process_image()` method in `image_node.py`:

```python
def process_image(self, pil_image):
    # Apply different filters:
    processed = grayscale(pil_image)  # Current: grayscale
    # processed = blur(pil_image)  # Uncomment for blur
    # processed = flip_horizontal(pil_image)  # Uncomment for flip
    return processed
```

The filters are defined in `camera_processing_pkg/filters.py`.

## Troubleshooting

### Camera topics not appearing:
- Check if RealSense camera is connected and powered on
- Try `lsusb` to see connected USB devices
- Check ROS2 logs: `ros2 run rclpy_message_converter` for debugging

### Image processing node not receiving images:
- Verify camera topics are publishing: `ros2 topic list`
- Check that the node name matches: `image_node` should be running
- Check for errors: `ros2 node list` to see active nodes

### RVIZ not showing images:
- Make sure the `/processed_image` topic has been published at least once
- Try adding a Camera Info display as well (optional)

### Rosbag recording issues:
- Make sure all topics are actively publishing before recording
- Check disk space: `df -h`
- Rosbags can be large; be mindful of storage

## Project Structure
```
src/camera_processing_pkg/
├── camera_processing_pkg/
│   ├── __init__.py
│   ├── image_node.py          # ROS node (subscribes, processes, publishes)
│   ├── filters.py              # Image processing logic (separated from ROS)
│   └── utils.py
├── package.xml
└── setup.py
```

The separation of `image_node.py` (ROS-specific) and `filters.py` (image processing logic) makes it easy to test and reuse the filters independently of ROS.
