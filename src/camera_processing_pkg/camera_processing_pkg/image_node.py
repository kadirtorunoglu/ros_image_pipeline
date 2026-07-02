from PIL import Image
from filters import grayscale
from filters import resize_image
from filters import rotate_image
from filters import blur
from utils import image_info
from filters import adjust_brightness
from filters import flip_horizontal
from filters import add_text_watermark

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
from PIL import Image as PILImage
import numpy as np

class ImageProcessorNode(Node):
    def __init__(self):
        super().__init__('image_processor')
        
        # 1. ADIM: Kameradan gelen /image_raw kanalına abone ol
        self.subscription = self.create_subscription(
            Image, 
            '/image_raw', 
            self.image_callback, 
            10)
        
        # 4. ADIM (Hazırlık): İşlenmiş resmi basacağımız /image_processed kanalını oluştur
        self.publisher_ = self.create_publisher(Image, '/image_processed', 10)
        
        # ROS ve Python resimleri arasındaki çevirmenimiz
        self.bridge = CvBridge()
        
        self.get_logger().info("Görüntü düğümü ayağa kalktı! Kameradan veri bekleniyor...")

    def image_callback(self, msg):
        try:
            # 2. ADIM: ROS mesajını al, OpenCV formatına, oradan da Pillow'a çevir
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
            cv_image_rgb = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
            pil_img = PILImage.fromarray(cv_image_rgb)

            # 3. ADIM: Sizin filtreleri uygula (Kaan ve Deniz'in eklediklerini de buraya dizebilirsiniz)
            processed_pil = grayscale(pil_img)
            processed_pil = adjust_brightness(processed_pil, 1.2)
            
            # 4. ADIM: Filtrelenmiş Pillow resmini tekrar ROS mesajına çevir ve yayınla
            processed_cv = cv2.cvtColor(np.array(processed_pil), cv2.COLOR_RGB2BGR)
            ros_image_msg = self.bridge.cv2_to_imgmsg(processed_cv, "bgr8")
            
            self.publisher_.publish(ros_image_msg)

        except Exception as e:
            self.get_logger().error(f"Görüntü işlenirken bir şey patladı: {e}")

def main(args=None):
    rclpy.init(args=args)
    node = ImageProcessorNode()
    
    try:
        rclpy.spin(node) # Kodun kapanmasını engeller, sürekli çalışmasını sağlar
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()


    