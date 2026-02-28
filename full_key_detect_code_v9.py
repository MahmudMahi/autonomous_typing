import cv2
import serial
import time
import numpy as np
from ultralytics import YOLO
import pyrealsense2 as rs

# Setup serial communication
ser = serial.Serial('COM8', 9600)
time.sleep(2)

# Load YOLO model
model = YOLO("C:\\code\\my_model\\my_model.pt")
labels = model.names

# Get word input from user
word = input("Enter a word (lowercase only): ").strip()
target_letter_index = 0
awaiting_next = False

# Fallback detection timer
fallback_timer_start = None
in_fallback = False
fallback_group_detected = None
fallback_detected_letters = set()

# RealSense pipeline setup
pipeline = rs.pipeline()
config = rs.config()
config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
pipeline.start(config)
align = rs.align(rs.stream.color)

try:
    while True:
        frames = pipeline.wait_for_frames()
        aligned_frames = align.process(frames)
        depth_frame = aligned_frames.get_depth_frame()
        color_frame = aligned_frames.get_color_frame()

        if not depth_frame or not color_frame:
            continue

        color_image = np.asanyarray(color_frame.get_data())
        depth_image = np.asanyarray(depth_frame.get_data())

        red_cx, red_cy = 490, 160
        green_cx, green_cy = 320, 240

        distance = depth_frame.get_distance(red_cx, red_cy)
        results = model(color_image, verbose=False)
        detections = results[0].boxes
        print("\n========== FRAME DEBUG ==========")
        print("Target index:", target_letter_index)
        print("Awaiting next:", awaiting_next)
        print("Red cursor:", (red_cx, red_cy))
        print("Green cursor:", (green_cx, green_cy))
        print("Distance:", round(distance, 3))

        detected_now = []
        for det in detections:
            if det.conf.item() > 0.5:
                class_id = int(det.cls.item())
                name = labels[class_id].lower()
                x1, y1, x2, y2 = det.xyxy.cpu().numpy().squeeze().astype(int)
                cx = (x1 + x2) // 2
                cy = (y1 + y2) // 2
                detected_now.append(name)
                print(f"Detected: {name} | Conf: {round(det.conf.item(),2)} | Center: ({cx},{cy})")

        print("All detected letters:", detected_now)
        print("=================================\n")

        detected_labels = set()

        for det in detections:
            if det.conf.item() > 0.5:
                class_id = int(det.cls.item())
                detected_labels.add(labels[class_id].lower())

        action = "S"

        if awaiting_next:
            if "q" in detected_labels and "m" in detected_labels:
                ser.write("NL".encode())
                print("Sent: NL")
                awaiting_next = False
                target_letter_index += 1
            elif distance > 0.25:
                h_detected = False
                for det in detections:
                    if det.conf.item() > 0.5:
                        class_id = int(det.cls.item())
                        class_name = labels[class_id].lower()

                        if class_name == "h":
                            h_detected = True
                            x1, y1, x2, y2 = det.xyxy.cpu().numpy().squeeze().astype(int)
                            box_cx = (x1 + x2) // 2
                            box_cy = (y1 + y2) // 2

                            cv2.rectangle(color_image, (x1, y1), (x2, y2), (0, 255, 255), 2)
                            cv2.putText(color_image, f"h {int(det.conf.item()*100)}%", (x1, y1 - 10),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

                            if x1 <= green_cx <= x2 and y1 <= green_cy <= y2:
                                ser.write("NL".encode())
                                print("Sent: NL via H box")
                                awaiting_next = False
                                target_letter_index += 1
                                break
                            else:
                                is_left = green_cx < x1
                                is_right = green_cx > x2
                                is_above = green_cy < y1
                                is_below = green_cy > y2
                                same_vertical = x1 <= green_cx <= x2
                                same_horizontal = y1 <= green_cy <= y2
                                print("Relative Position:")
                                print("is_left:", is_left)
                                print("is_right:", is_right)
                                print("is_above:", is_above)
                                print("is_below:", is_below)
                                print("same_vertical:", same_vertical)
                                print("same_horizontal:", same_horizontal)
                                if is_left and is_above:
                                    action = "LU"
                                elif is_left and is_below:
                                    action = "LD"
                                elif is_right and is_above:
                                    action = "RU"
                                elif is_right and is_below:
                                    action = "RD"
                                elif is_left and same_horizontal:
                                    action = "LH"
                                elif is_right and same_horizontal:
                                    action = "RH"
                                elif is_above and same_vertical:
                                    action = "VU"
                                elif is_below and same_vertical:
                                    action = "VD"
                                else:
                                    action = "S"
                            break

                if not h_detected:
                    found_a = any(labels[int(det.cls.item())].lower() == "a" and det.conf.item() > 0.5 for det in detections)
                    found_l = any(labels[int(det.cls.item())].lower() == "l" and det.conf.item() > 0.5 for det in detections)

                    if found_a:
                        action = "LH"
                        cv2.putText(color_image, "Fallback: 'a' detected → RH", (10, 150),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 100, 255), 2)
                    elif found_l:
                        action = "RH"
                        cv2.putText(color_image, "Fallback: 'l' detected → LH", (10, 150),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 100, 255), 2)
                    else:
                        action = "WT"
                        cv2.putText(color_image, "Searching for 'h' or fallback 'a'/'l'", (10, 150),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 200, 255), 2)
            else:
                action = "WT"
                cv2.putText(color_image, "Waiting: q + m", (10, 150),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 100, 255), 2)
        else:
            if target_letter_index < len(word):
                current_letter = word[target_letter_index]
                current_letter_detected = False

                for det in detections:
                    conf = det.conf.item()
                    if conf > 0.5:
                        class_id = int(det.cls.item())
                        class_name = labels[class_id].lower()

                        if class_name == current_letter:
                            print(">>> MATCHED TARGET LETTER <<<")
                            print("Current letter:", current_letter)
                            print("Box center:", (box_cx, box_cy))
                            print("Red cursor:", (red_cx, red_cy))
                            current_letter_detected = True
                            fallback_timer_start = None
                            in_fallback = False
                            fallback_group_detected = None
                            fallback_detected_letters.clear()

                            x1, y1, x2, y2 = det.xyxy.cpu().numpy().squeeze().astype(int)
                            box_cx = (x1 + x2) // 2
                            box_cy = (y1 + y2) // 2

                            cv2.rectangle(color_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
                            cv2.putText(color_image, f"{class_name} {int(conf*100)}%", (x1, y1 - 10),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

                            half_width = (x2 - x1) // 2
                            half_height = (y2 - y1) // 2
                            sec_x1 = x1 + ((x2 - x1 - half_width) // 2)
                            sec_y1 = y1
                            sec_x2 = sec_x1 + half_width
                            sec_y2 = sec_y1 + half_height
                            cv2.rectangle(color_image, (sec_x1, sec_y1), (sec_x2, sec_y2), (255, 0, 0), 2)

                            if x1 <= red_cx <= x2 and y1 <= red_cy <= y2:
                                if distance < 0.185 and sec_x1 <= red_cx <= sec_x2 and sec_y1 <= red_cy <= sec_y2:
                                    ser.write("TX".encode())
                                    print("Sent: TX (1s delay)")
                                    time.sleep(1)
                                    awaiting_next = True
                                    action = "S"
                                elif distance < 0.21:
                                    if sec_x1 <= red_cx <= sec_x2 and sec_y1 <= red_cy <= sec_y2:
                                        action = "FC"
                                    elif red_cy > sec_y2:
                                        action = "UC"
                                    elif red_cx < sec_x1:
                                        action = "RC"
                                    elif red_cx > sec_x2:
                                        action = "LC"
                                    else:
                                        action = "CX"
                                else:
                                    action = "CX"
                            else:
                                is_left = red_cx < x1
                                is_right = red_cx > x2
                                is_above = red_cy < y1
                                is_below = red_cy > y2
                                same_vertical = x1 <= red_cx <= x2
                                same_horizontal = y1 <= red_cy <= y2

                                if is_left and is_above:
                                    action = "LU"
                                elif is_left and is_below:
                                    action = "LD"
                                elif is_right and is_above:
                                    action = "RU"
                                elif is_right and is_below:
                                    action = "RD"
                                elif is_left and same_horizontal:
                                    action = "LH"
                                elif is_right and same_horizontal:
                                    action = "RH"
                                elif is_above and same_vertical:
                                    action = "VU"
                                elif is_below and same_vertical:
                                    action = "VD"
                                else:
                                    action = "S"
                            break

                if not current_letter_detected:
                    if fallback_timer_start is None:
                        fallback_timer_start = time.time()
                    elif time.time() - fallback_timer_start > 3:
                        in_fallback = True

                if in_fallback:
                    group1 = {"q", "a", "z"}
                    group2 = {"p", "l", "m"}
                    seen = set()

                    for det in detections:
                        if det.conf.item() > 0.5:
                            class_id = int(det.cls.item())
                            class_name = labels[class_id].lower()
                            seen.add(class_name)

                    if fallback_group_detected is None:
                        if group1 & seen:
                            fallback_group_detected = "G1"
                            fallback_detected_letters |= group1 & seen
                        elif group2 & seen:
                            fallback_group_detected = "G2"
                            fallback_detected_letters |= group2 & seen
                        else:
                            action = "WT"
                    else:
                        group = group1 if fallback_group_detected == "G1" else group2
                        fallback_detected_letters |= group & seen
                        if fallback_detected_letters >= group:
                            action = "LH" if fallback_group_detected == "G1" else "RH"
                            print(">>> FINAL ACTION DECIDED:", action)
                            ser.write(action.encode())
                            print(f"Sent: {action} (Fallback complete)")
                            in_fallback = False
                            fallback_timer_start = None
                            fallback_group_detected = None
                            fallback_detected_letters.clear()
                        else:
                            action = "WT"

                    cv2.putText(color_image, "Fallback Mode Active", (10, 180),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 0, 255), 2)
            else:
                cv2.putText(color_image, "All letters complete", (10, 90),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        cv2.circle(color_image, (red_cx, red_cy), 5, (0, 0, 255), -1)
        cv2.circle(color_image, (green_cx, green_cy), 5, (0, 255, 0), -1)

        cv2.putText(color_image, f"Distance: {distance:.2f} m", (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        cv2.putText(color_image, f"Sent: {action}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

        if target_letter_index < len(word) and not awaiting_next:
            cv2.putText(color_image, f"Target: {word[target_letter_index]}", (10, 120),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 200, 200), 2)

        if action not in ["S", "WAIT"]:
            ser.write(action.encode())
            print("Sent:", action)

        print("Frame Final Action:", action)
        print("----------------------------------")
        cv2.imshow("YOLO Typing Trainer", color_image)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    pipeline.stop()
    cv2.destroyAllWindows()
    ser.close()
