import rclpy
from rclpy.node import Node
from std_msgs.msg import String

import json


# -------------------------------------------------
# IoU FUNCTION (Explainable association logic)
# -------------------------------------------------
def iou(boxA, boxB):

    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])

    inter = max(0, xB - xA) * max(0, yB - yA)
    if inter == 0:
        return 0.0

    areaA = (boxA[2] - boxA[0]) * (boxA[3] - boxA[1])
    areaB = (boxB[2] - boxB[0]) * (boxB[3] - boxB[1])

    return inter / float(areaA + areaB - inter)


# -------------------------------------------------
# Track Object
# -------------------------------------------------
class Track:

    def __init__(self, tid, det):
        self.id = tid
        self.bbox = det["bbox"]
        self.class_id = det["class_id"]
        self.missed = 0
        self.state = "active"
        self.history = []


# -------------------------------------------------
# Multi Object Tracker Node
# -------------------------------------------------
class TrackerNode(Node):

    def __init__(self):
        super().__init__('tracker_node')

        self.subscription = self.create_subscription(
            String,
            '/detections',
            self.detection_callback,
            10
        )

        self.publisher_ = self.create_publisher(
            String,
            '/tracks',
            10
        )

        self.tracks = []
        self.next_id = 1

        self.IOU_THRESH = 0.3
        self.MAX_MISSED = 10

        self.get_logger().info("Tracker Node Started")

    # -------------------------------------------------
    def detection_callback(self, msg):

        detections = json.loads(msg.data)

        assigned = set()

        # ------------------------------
        # Associate detections to tracks
        # ------------------------------
        for track in self.tracks:

            best_iou = 0
            best_idx = -1

            for i, det in enumerate(detections):

                if i in assigned:
                    continue

                score = iou(track.bbox, det["bbox"])

                if score > best_iou:
                    best_iou = score
                    best_idx = i

            if best_iou > self.IOU_THRESH:

                det = detections[best_idx]

                track.bbox = det["bbox"]
                track.history.append(track.bbox)
                track.missed = 0
                track.state = "active"

                assigned.add(best_idx)

            else:
                track.missed += 1
                track.state = "lost"

        # ------------------------------
        # Create new tracks
        # ------------------------------
        for i, det in enumerate(detections):

            if i not in assigned and det["confidence"] > 0.5:

                self.tracks.append(Track(self.next_id, det))
                self.next_id += 1

        # ------------------------------
        # Delete dead tracks
        # ------------------------------
        self.tracks = [
            t for t in self.tracks if t.missed < self.MAX_MISSED
        ]

        # ------------------------------
        # Publish track output
        # ------------------------------
        output = []

        for t in self.tracks:
            output.append({
                "track_id": int(t.id),
                "class_id": int(t.class_id),
                "bbox": t.bbox,
                "state": t.state
            })

        out_msg = String()
        out_msg.data = json.dumps(output, default=int)

        self.publisher_.publish(out_msg)


# -------------------------------------------------
def main(args=None):

    rclpy.init(args=args)

    node = TrackerNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()
