# Basic ROS 2 program to subscribe to real-time streaming 
# video from your built-in webcam
# Author:
# - Addison Sears-Collins
# - https://automaticaddison.com
  
# Import the necessary libraries
import rclpy # Python library for ROS 2
from rclpy.node import Node # Handles the creation of nodes
from sensor_msgs.msg import Image # Image is the message type
from px4_msgs.msg import SensorGps
from cv_bridge import CvBridge # Package to convert between ROS and OpenCV Images
import cv2 # OpenCV library
from ultralytics import YOLO # YOLO library
import requests
import base64

# Load the YOLOv8 model
# TODO: Replace 'your_model.pt' with the actual name of your model file.
model = YOLO('custom_model/your_model.pt')

class ImageSubscriber(Node):
  """
  Create an ImageSubscriber class, which is a subclass of the Node class.
  """
  def __init__(self):
    """
    Class constructor to set up the node
    """
    # Initiate the Node class's constructor and give it a name
    super().__init__('image_subscriber')
      
    # Create the subscriber. This subscriber will receive an Image
    # from the video_frames topic. The queue size is 10 messages.
    self.subscription = self.create_subscription(
      Image, 
      'camera', 
      self.listener_callback, 
      10)
    self.subscription # prevent unused variable warning
      
    # Create a subscriber for the GPS data
    self.gps_subscription = self.create_subscription(
      SensorGps,
      '/fmu/sensor_gps/in',
      self.gps_callback,
      10)
    self.gps_subscription # prevent unused variable warning

    # Used to convert between ROS and OpenCV images
    self.br = CvBridge()
   
    # Store the latest GPS coordinates
    self.latitude = 0.0
    self.longitude = 0.0

  def gps_callback(self, data):
    """
    Callback function for the GPS data.
    """
    self.latitude = data.lat / 1e7
    self.longitude = data.lon / 1e7

  def listener_callback(self, data):
    """
    Callback function.
    """
    # Display the message on the console
    self.get_logger().info('Receiving video frame')
 
    # Convert ROS Image message to OpenCV image
    current_frame = self.br.imgmsg_to_cv2(data, desired_encoding="bgr8")
    image = current_frame
    # Object Detection
    # TODO: Replace 'fire' and 'smoke' with the actual class names from your model if they are different.
    results = model.predict(image, classes=['fire', 'smoke'])

    # If fire or smoke is detected, send an alert to the web dashboard
    if len(results[0].boxes) > 0:
        print("Fire or smoke detected!")
        _, buffer = cv2.imencode('.jpg', image)
        image_bytes = buffer.tobytes()
        payload = {
            'latitude': self.latitude,
            'longitude': self.longitude
        }
        files = {
            'image': ('image.jpg', image_bytes, 'image/jpeg')
        }
        try:
            response = requests.post('http://127.0.0.1:5000/alert', data=payload, files=files)
            if response.status_code == 200:
                print("Alert sent successfully!")
            else:
                print(f"Failed to send alert. Status code: {response.status_code}")
        except Exception as e:
            print(f"Failed to send alert: {e}")

    img = results[0].plot()
    # Show Results
    cv2.imshow('Detected Frame', img)    
    cv2.waitKey(1)
  
def main(args=None):
  
  # Initialize the rclpy library
  rclpy.init(args=args)
  
  # Create the node
  image_subscriber = ImageSubscriber()
  
  # Spin the node so the callback function is called.
  rclpy.spin(image_subscriber)
  
  # Destroy the node explicitly
  # (optional - otherwise it will be done automatically
  # when the garbage collector destroys the node object)
  image_subscriber.destroy_node()
  
  # Shutdown the ROS client library for Python
  rclpy.shutdown()
  
if __name__ == '__main__':
  main()
