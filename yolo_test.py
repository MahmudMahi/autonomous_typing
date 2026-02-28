# import cv2
# import numpy as np
# import pyrealsense2 as rs
# from ultralytics import YOLO

# # ---- Load YOLO model ----
# model = YOLO("C:\\code\\my_model\\my_model.pt")
# labels = model.names
# print("Model labels:", labels)

# # ---- RealSense camera setup ----
# pipeline = rs.pipeline()
# config = rs.config()
# config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
# pipeline.start(config)

# try:
#     while True:
#         frames = pipeline.wait_for_frames()
#         color_frame = frames.get_color_frame()
#         if not color_frame:
#             continue

#         color_image = np.asanyarray(color_frame.get_data())

#         # ---- Run YOLO detection ----
#         results = model(color_image, verbose=False)
#         detected_labels = set()

#         for det in results[0].boxes:
#             conf = det.conf.item()
#             if conf > 0.2:  # lower threshold for testing
#                 class_id = int(det.cls.item())
#                 class_name = labels[class_id].lower()
#                 detected_labels.add(class_name)

#                 # Draw bounding box
#                 x1, y1, x2, y2 = det.xyxy.cpu().numpy().squeeze().astype(int)
#                 cv2.rectangle(color_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
#                 cv2.putText(color_image, f"{class_name} {conf:.2f}", (x1, y1 - 10),
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

#         print("Detected letters in frame:", detected_labels)

#         # ---- Show camera feed ----
#         cv2.imshow("YOLO Test", color_image)
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

# finally:
#     pipeline.stop()
#     cv2.destroyAllWindows()

import cv2
import numpy as np
import pyrealsense2 as rs
from ultralytics import YOLO

# -----------------------
# Load model
# -----------------------
model = YOLO("C:\\code\\my_model\\train\\weights\\best.pt")
labels = model.names
print("Model names: ", model.names)

print("========== MODEL INFO ==========")
print("Number of classes:", len(labels))
print("Class labels:", labels)
print("================================")

# # -----------------------
# # RealSense setup
# # -----------------------
# pipeline = rs.pipeline()
# config = rs.config()
# config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
# pipeline.start(config)

# try:
#     while True:
#         frames = pipeline.wait_for_frames()
#         color_frame = frames.get_color_frame()

#         if not color_frame:
#             continue

#         color_image = np.asanyarray(color_frame.get_data())

#         # -----------------------
#         # Run YOLO
#         # -----------------------
#         results = model(color_image, verbose=False)
#         boxes = results[0].boxes

#         print("\n--- NEW FRAME ---")

#         if boxes is None or len(boxes) == 0:
#             print("NO DETECTIONS AT ALL")
#         else:
#             for det in boxes:
#                 conf = float(det.conf.item())
#                 class_id = int(det.cls.item())
#                 class_name = labels[class_id]

#                 print(f"Class ID: {class_id}")
#                 print(f"Label: {class_name}")
#                 print(f"Confidence: {conf:.4f}")
#                 print("------------------")

#                 # Draw box even if confidence is low
#                 x1, y1, x2, y2 = det.xyxy.cpu().numpy().squeeze().astype(int)
#                 cv2.rectangle(color_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
#                 cv2.putText(color_image,
#                             f"{class_name} {conf:.2f}",
#                             (x1, y1 - 10),
#                             cv2.FONT_HERSHEY_SIMPLEX,
#                             0.6,
#                             (0, 255, 0),
#                             2)

#         cv2.imshow("RAW YOLO DEBUG", color_image)

#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

# finally:
#     pipeline.stop()
#     cv2.destroyAllWindows()