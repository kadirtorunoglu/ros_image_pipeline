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

        # Subscribe to RealSense camera topic
        self.subscription = self.create_subscription(
            Image,
            '/camera/camera/color/image_raw',   # <-- Fixed topic
            self.image_callback,
            10
        )

        # Publisher for processed images
        self.publisher = self.create_publisher(
            Image,
            '/processed_image',
            10
        )

        self.get_logger().info(
            "Image Processing Node started.\n"
            "Subscribed to: /camera/camera/color/image_raw\n"
            "Publishing to: /processed_image"
        )

    def image_callback(self, msg):
        """Process each incoming image."""

        self.get_logger().info("Received image")

        try:
            # Convert ROS Image -> OpenCV
            cv_image = self.bridge.imgmsg_to_cv2(
                msg,
                desired_encoding='bgr8'
            )

            # Convert OpenCV (BGR) -> PIL (RGB)
            rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
            pil_image = PILImage.fromarray(rgb_image)

            # Apply grayscale filter
            processed_pil = grayscale(pil_image)

            # Convert PIL grayscale -> NumPy
            processed_cv = np.array(processed_pil)

            # Convert NumPy -> ROS Image
            output_msg = self.bridge.cv2_to_imgmsg(
                processed_cv,
                encoding='mono8'
            )

            output_msg.header = msg.header

            # Publish processed image
            self.publisher.publish(output_msg)

            self.get_logger().info("Published processed image")

        except Exception as e:
            self.get_logger().error(f"Processing failed: {e}")


def main(args=None):
    rclpy.init(args=args)

    node = ImageProcessingNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()