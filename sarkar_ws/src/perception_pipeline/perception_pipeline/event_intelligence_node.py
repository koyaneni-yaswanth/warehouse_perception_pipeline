import rclpy
from rclpy.node import Node
from std_msgs.msg import String

import json


# -------------------------------------------------
# CONFIGURATION PARAMETERS
# -------------------------------------------------
ZONE_X_THRESHOLD = 400        # virtual vertical zone line
STATIONARY_PIX_THRESHOLD = 3  # movement threshold
STATIONARY_FRAMES = 15        # frames to consider stationary
ALERT_DISTANCE = 3.0          # meters


# -------------------------------------------------
class EventIntelligenceNode(Node):

    def __init__(self):
        super().__init__('event_intelligence_node')

        self.subscription = self.create_subscription(
            String,
            '/spatial_tracks',
            self.callback,
            10
        )

        self.publisher_ = self.create_publisher(
            String,
            '/events',
            10
        )

        # Internal memory
        self.entered_ids = set()
        self.stationary_counter = {}
        self.history = {}

        self.get_logger().info("Event Intelligence Node Started")

    # -------------------------------------------------
    def callback(self, msg):

        tracks = json.loads(msg.data)

        events = {
            "closest_object": None,
            "zone_count": 0,
            "stationary": [],
            "alerts": []
        }

        min_distance = 9999

        # -------------------------------------------
        # Process each track
        # -------------------------------------------
        for t in tracks:

            tid = t["track_id"]
            bbox = t["bbox"]
            distance = t["distance"]

            cx = int((bbox[0] + bbox[2]) / 2)

            # -------------------------
            # 1. Closest Object Logic
            # -------------------------
            if distance < min_distance:
                min_distance = distance
                events["closest_object"] = int(tid)

            # -------------------------
            # 2. Zone Entry Counting
            # -------------------------
            if cx > ZONE_X_THRESHOLD:
                self.entered_ids.add(tid)

            # -------------------------
            # 3. Stationary Detection
            # -------------------------
            if tid not in self.history:
                self.history[tid] = []

            self.history[tid].append(bbox)

            if len(self.history[tid]) > 5:

                prev_bbox = self.history[tid][-5]
                motion = abs(prev_bbox[0] - bbox[0])

                if motion < STATIONARY_PIX_THRESHOLD:
                    self.stationary_counter[tid] = self.stationary_counter.get(tid, 0) + 1
                else:
                    self.stationary_counter[tid] = 0

                if self.stationary_counter.get(tid, 0) > STATIONARY_FRAMES:
                    events["stationary"].append(int(tid))

            # -------------------------
            # 4. Alert if too close
            # -------------------------
            if distance < ALERT_DISTANCE:
                events["alerts"].append({
                    "track_id": int(tid),
                    "type": "too_close"
                })

        events["zone_count"] = len(self.entered_ids)

        # Publish events
        out_msg = String()
        out_msg.data = json.dumps(events, default=int)

        self.publisher_.publish(out_msg)
# -------------------------------------------------
def main(args=None):

    rclpy.init(args=args)

    node = EventIntelligenceNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()
