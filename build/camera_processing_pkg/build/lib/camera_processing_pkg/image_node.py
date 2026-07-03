import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
from PIL import Image as PILImage
import numpy as np

# Filtreyi dahil ettiğimiz yer (az önce düzelttiğin haliyle)
from camera_processing_pkg.filters import grayscale

class MacWebcamNode(Node):
    def __init__(self):
        super().__init__('mac_webcam_node')
        
        # processed_data kanalına yayın yapacağız
        self.publisher_ = self.create_publisher(Image, '/processed_data', 10)
        self.bridge = CvBridge()
        
        # Mac'in kendi web kamerasını açar (0 ID'si ile)
        self.cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        # Yaklaşık 30 FPS hızında çalışması için zamanlayıcı
        self.timer = self.create_timer(0.033, self.timer_callback)
        
        self.get_logger().info("Mac Webcam Node çalışıyor! Görüntü /processed_data kanalına basılıyor...")

    def timer_callback(self):
        ret, frame = self.cap.read()
        if not ret:
            self.get_logger().error("Kameradan görüntü alınamadı.")
            return

        try:
            # 1. OpenCV formatından (BGR) Pillow formatına (RGB) çevir
            cv_image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_img = PILImage.fromarray(cv_image_rgb)

            # 2. Filtreyi uygula
            processed_pil = grayscale(pil_img)
            
            # 3. Tekrar OpenCV formatına çevir
            processed_cv = cv2.cvtColor(np.array(processed_pil), cv2.COLOR_RGB2BGR)

            # 4. ROS mesajına dönüştür ve yayınla
            ros_image_msg = self.bridge.cv2_to_imgmsg(processed_cv, "bgr8")
            self.publisher_.publish(ros_image_msg)

        except Exception as e:
            self.get_logger().error(f"İşleme sırasında hata: {e}")

    def destroy_node(self):
        self.cap.release()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = MacWebcamNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()