import cv2
import numpy as np
import cvzone
import datetime as dt
import os
from data.db import get_connection
from deep_sort_realtime.deepsort_tracker import DeepSort
from ultralytics import YOLO

outlet_name = "Timoho" # Change this to the name of the outlet

def RGB(event, x, y, flags, param):
    if event == cv2.EVENT_MOUSEMOVE:
        point = [x, y]
        print(point)

# Connect to the MongoDB database
try:
    client = get_connection()
    print("(model) Connected to MongoDB")
    db = client['restaurant']
    collection = db['visitor_data']
except:
    print("(model) Could not connect to MongoDB")

cv2.namedWindow('RGB')
cv2.setMouseCallback('RGB', RGB)

# Load class names
with open("./label/label.txt", "r") as f:
    class_names = f.read().splitlines()

# Load the model
model = YOLO("./models/model.onnx")

# Initialize the DeepSort object
tracker = DeepSort()

# Open the webcam
cap = cv2.VideoCapture(0)
count = 0

area = [(0, 416), (799, 416), (799, 50), (0, 50)]

people_count = []
people_info = {}

while True:
    # Read a frame from the video
    start = dt.datetime.now()
    ret, frame = cap.read()
    if not ret:
        break
        
    frame = cv2.resize(frame, (800, 640))
        
    # Run YOLO tracking on the frame, persisting tracks between frames
    results = model.track(frame, tracker, persist=True)
    results = list(results)

    # Check if there are any boxes in the results
    if results and results[0].boxes is not None and results[0].boxes.id is not None:
        # Get the boxes (x, y, w, h), class IDs, track IDs, and confidences
        class_ids = results[0].boxes.cls.int().cpu().tolist()
        boxes = results[0].boxes.xyxy.int().cpu().tolist()  # Bounding boxes
        track_ids = results[0].boxes.id.int().cpu().tolist()  # Track IDs
        current_track_ids = []
    
        for box, track_id, class_id in zip(boxes, track_ids, class_ids):
            c = class_names[class_id]
            x1, y1, x2, y2 = box
            cx = int(x1 + x2) // 2
            cy = int(y1 + y2) // 2
            
            end = dt.datetime.now()

            fps_text = f"FPS: {1 / (end - start).total_seconds():.2f}"
            cv2.putText(frame, fps_text, (600, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            gender = c[0]
            age = c[c.index('- ')+1:]

            print(gender, age)

            if c in class_names:
                result = cv2.pointPolygonTest(np.array(area, np.int32), (cx, cy), False)
            if result == 1:
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cvzone.putTextRect(frame, f'{track_id}', (x1, y2), 1, 1)
                cvzone.putTextRect(frame, f'{c}', (x1, y1), 1, 1)
                if track_id not in people_count:
                    people_count.append(track_id)
                    people_count = list(set(people_count))
                    # Insert the data into the MongoDB database
                    people_info[track_id] = {
                    "track_id": track_id,
                    "hari": end.strftime("%A"),
                    "jam_dilayani": end.hour * 3600 + end.minute * 60 + end.second,
                    "gender": gender,
                    "age": int(age),
                    "outlet": outlet_name
                    }
                    # insert data to MongoDB
                    try:
                        collection.insert_one(people_info[track_id])
                    except:
                        print("(model) Could not insert data to MongoDB")
            else:
                people_count.clear()
            current_track_ids.append(track_id)

    # Remove track_ids that are no longer inside the box
    people_count = [track_id for track_id in people_count if track_id in current_track_ids]

    p_counter = len(people_count)

    cvzone.putTextRect(frame, f'Counter: {p_counter}', (50,50), 1, 1)

    cv2.polylines(frame,[np.array(area,np.int32)], True, (0,255,0))

    cv2.imshow("Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

    if os.path.exists('stop_flag.txt'):
        print('Camera stopped')
        break

# Release the video capture object and close the display window
cap.release()
cv2.destroyAllWindows()