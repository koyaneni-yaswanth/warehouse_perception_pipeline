import rclpy
from rclpy.node import Node
from std_msgs.msg import String

import json


# -------------------------------------------------
# Camera Model Assumptions
# -------------------------------------------------
FOCAL_LENGTH = 800.0      # pixels (assumed)
REAL_OBJECT_HEIGHT = 1.7  # meters (e.g., person / box approx)
CAMERA_HEIGHT = 1.2       # meters (not used yet but realistic)


# -------------------------------------------------
# Distance Estimation Function
# -------------------------------------------------
def estimate_distance(bbox):

    x1, y1, x2, y2 = bbox

    pixel_height = max(1, (y2 - y1))

    distance = (REAL_OBJECT_HEIGHT * FOCAL_LENGTH) / float(pixel_height)

    return round(distance, 2)


# -------------------------------------------------
# Spatial Reasoning Node
# -------------------------------------------------
class SpatialReasoningNode(Node):

    def __init__(self):
        super().__init__('spatial_reasoning_node')

        # Subscribe to tracks from tracker node
        self.subscription = self.create_subscription(
            String,
            '/tracks',
            self.track_callback,
            10
        )

        # Publish enriched tracks
        self.publisher_ = self.create_publisher(
            String,
            '/spatial_tracks',
            10
        )

        self.get_logger().info("Spatial Reasoning Node Started")

    # -------------------------------------------------
    def track_callback(self, msg):

        tracks = json.loads(msg.data)

        enriched = []

        for t in tracks:

            bbox = t["bbox"]

            distance = estimate_distance(bbox)

            enriched.append({
                "track_id": int(t["track_id"]),
                "class_id": int(t["class_id"]),
                "bbox": bbox,
                "state": t["state"],
                "distance": float(distance)
            })

        out_msg = String()
        out_msg.data = json.dumps(enriched, default=int)

        self.publisher_.publish(out_msg)


# -------------------------------------------------
def main(args=None):

    rclpy.init(args=args)

    node = SpatialReasoningNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()
