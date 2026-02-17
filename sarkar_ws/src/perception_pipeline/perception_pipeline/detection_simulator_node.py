import rclpy
from rclpy.node import Node
from std_msgs.msg import String

import json
import random
import numpy as np


IMAGE_W = 1280
IMAGE_H = 720
FRAME_COUNT = 220


class DetectionSimulator(Node):

    def __init__(self):
        super().__init__('detection_simulator')

        # Publisher
        self.publisher_ = self.create_publisher(
            String,
            '/detections',
            10
        )

        # Timer (20 Hz approx)
        self.timer = self.create_timer(0.05, self.publish_frame)

        self.frame_id = 0

        # Simulated objects (ground truth motion)
        self.objects = {
            0: {"pos": np.array([200, 300], dtype=float),
                "vel": np.array([2, 0], dtype=float)},
            1: {"pos": np.array([600, 350], dtype=float),
                "vel": np.array([-1, 0], dtype=float)}
        }

        self.get_logger().info("Detection Simulator Started")

    # ---------------------------------------------------
    # IMPORTANT: Convert numpy values -> python int
    # ---------------------------------------------------
    def jitter_box(self, box, noise=5):
        x1, y1, x2, y2 = box

        j = np.random.randint(-noise, noise, 4)

        return [
            int(max(0, x1 + int(j[0]))),
            int(max(0, y1 + int(j[1]))),
            int(min(IMAGE_W, x2 + int(j[2]))),
            int(min(IMAGE_H, y2 + int(j[3])))
        ]

    # ---------------------------------------------------
    def publish_frame(self):

        if self.frame_id >= FRAME_COUNT:
            self.get_logger().info("Simulation finished.")
            self.timer.cancel()
            return

        detections = []

        # Simulate moving objects
        for obj_id, obj in self.objects.items():

            obj["pos"] += obj["vel"]

            base_box = [
                int(obj["pos"][0]),
                int(obj["pos"][1]),
                int(obj["pos"][0] + 80),
                int(obj["pos"][1] + 160)
            ]

            # ---------------------------
            # Missed detection
            # ---------------------------
            if random.random() < 0.1:
                continue

            detections.append({
                "frame_id": int(self.frame_id),
                "bbox": self.jitter_box(base_box),
                "confidence": float(round(random.uniform(0.7, 0.95), 2)),
                "class_id": int(obj_id % 2)
            })

            # ---------------------------
            # Duplicate detection
            # ---------------------------
            if random.random() < 0.15:
                detections.append({
                    "frame_id": int(self.frame_id),
                    "bbox": self.jitter_box(base_box, 10),
                    "confidence": float(round(random.uniform(0.4, 0.6), 2)),
                    "class_id": int(obj_id % 2)
                })

        # ---------------------------
        # False positive detection
        # ---------------------------
        if random.random() < 0.2:
            detections.append({
                "frame_id": int(self.frame_id),
                "bbox": [
                    int(random.randint(0, 1000)),
                    200,
                    int(random.randint(200, 1200)),
                    500
                ],
                "confidence": float(0.3),
                "class_id": int(0)
            })

        # ---------------------------------------------------
        # Publish as JSON string
        # default=int ensures numpy types never crash ROS
        # ---------------------------------------------------
        msg = String()
        msg.data = json.dumps(detections, default=int)

        self.publisher_.publish(msg)

        self.get_logger().info(f"Published frame {self.frame_id}")

        self.frame_id += 1


# ---------------------------------------------------
def main(args=None):
    rclpy.init(args=args)

    node = DetectionSimulator()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()
