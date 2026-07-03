import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/mnt/c/Users/Husein Abdullozoda/Desktop/ros_image_pipeline/install/camera_processing_pkg'
