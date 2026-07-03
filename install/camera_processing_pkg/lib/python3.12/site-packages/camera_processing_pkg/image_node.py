import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
from PIL import Image as PILImage
import numpy as np

# Import image processing filters
from camera_processing_pkg.filters import grayscale


class ImageProcessingNode(Node):
    """ROS2 node that subscribes to camera images, processes them, and publishes results."""
    
    def __init__(self):
        super().__init__('image_processing_node')
        
        self.bridge = CvBridge()
        
        # Subscribe to incoming camera images
        # Adjust the topic name based on your camera setup (e.g., /camera/color/image_raw for RealSense)
        self.subscription = self.create_subscription(
            Image,
            '/camera/color/image_raw',
            self.image_callback,
            10
        )
        
        # Publisher for processed images
        self.publisher = self.create_publisher(Image, '/processed_image', 10)
        
        self.get_logger().info("Image Processing Node started. Subscribing to /camera/color/image_raw")

    def image_callback(self, msg):
        """Callback to process incoming images."""
        try:
            # Convert ROS Image message to OpenCV format
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            # Convert to RGB for PIL
            cv_image_rgb = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
            pil_image = PILImage.fromarray(cv_image_rgb)
            
            # Apply image processing (using grayscale filter)
            processed_pil = self.process_image(pil_image)
            
            # Convert back to OpenCV format
            processed_cv = cv2.cvtColor(np.array(processed_pil), cv2.COLOR_RGB2BGR)
            
            # Convert back to ROS Image message and publish
            output_msg = self.bridge.cv2_to_imgmsg(processed_cv, encoding='bgr8')
            output_msg.header = msg.header  # Preserve the original header with timestamp
            self.publisher.publish(output_msg)
            
        except Exception as e:
            self.get_logger().error(f"Error processing image: {e}")

    def process_image(self, pil_image):
        """
        Apply image processing filters.
        Separated from ROS-specific code for modularity.
        """
        # Apply grayscale filter
        processed = grayscale(pil_image)
        return processed


def main(args=None):
    rclpy.init(args=args)
    node = ImageProcessingNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        rclpy.shutdown()


if __name__ == '__main__':
    main()