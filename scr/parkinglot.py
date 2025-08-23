import cv2
import face_recognition
import numpy as np
import time

# Sample authorized users face encodings (normally you would load from images)
# For demo: load face encodings from local images of authorized users
known_face_encodings = []
known_face_names = []

def load_known_faces():
    # Add your user images here
    users = {
        "Alice": "alice.jpg",
        "Bob": "bob.jpg"
    }
    for name, file in users.items():
        image = face_recognition.load_image_file(file)
        encoding = face_recognition.face_encodings(image)[0]
        known_face_encodings.append(encoding)
        known_face_names.append(name)

# Simulate parking spots status (True=available, False=occupied)
parking_spots = {
    1: True,
    2: True,
    3: False,
    4: True,
    5: False
}

def find_available_spot():
    for spot, available in parking_spots.items():
        if available:
            return spot
    return None

def assign_spot(spot):
    parking_spots[spot] = False

def release_spot(spot):
    parking_spots[spot] = True

def print_led_guidance(spot):
    # Simulate dynamic LED guidance with prints
    print(f"[LED Guidance] Please proceed to parking spot #{spot}")

def main():
    load_known_faces()
    video_capture = cv2.VideoCapture(0)
    
    process_this_frame = True
    
    assigned_spot = None

    print("Starting AI-Powered Smart Parking Lot System")
    print("Press 'q' to quit.")
    
    while True:
        ret, frame = video_capture.read()
        if not ret:
            break
        
        # Resize frame for faster face recognition processing
        small_frame = cv2.resize(frame, (0,0), fx=0.25, fy=0.25)
        rgb_small_frame = small_frame[:, :, ::-1]
        
        if process_this_frame:
            # Find all face locations and encodings in current frame
            face_locations = face_recognition.face_locations(rgb_small_frame)
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
            
            face_names = []
            for face_encoding in face_encodings:
                matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
                name = "Unknown"
                
                face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
                if len(face_distances) > 0:
                    best_match_index = np.argmin(face_distances)
                    if matches[best_match_index]:
                        name = known_face_names[best_match_index]
                
                face_names.append(name)
                
                # If recognized user and no spot assigned yet
                if name != "Unknown" and assigned_spot is None:
                    spot = find_available_spot()
                    if spot is not None:
                        assign_spot(spot)
                        assigned_spot = spot
                        print(f"Welcome {name}! Your assigned parking spot is #{spot}")
                        print_led_guidance(spot)
                    else:
                        print(f"Sorry {name}, no parking spots available.")
        
        process_this_frame = not process_this_frame
        
        # Display the results on screen
        for (top, right, bottom, left), name in zip(face_locations, face_names):
            # Scale back up face locations since frame was scaled to 1/4
            top *= 4
            right *= 4
            bottom *= 4
            left *= 4
            
            # Draw a box around the face
            cv2.rectangle(frame, (left, top), (right, bottom), (0,255,0), 2)
            
            # Draw label with name
            cv2.rectangle(frame, (left, bottom-35), (right, bottom), (0,255,0), cv2.FILLED)
            font = cv2.FONT_HERSHEY_DUPLEX
            cv2.putText(frame, name, (left+6, bottom-6), font, 1.0, (255,255,255), 1)
        
        cv2.imshow('Smart Parking Lot Face ID', frame)
        
        # Quit on 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # Release resources and clear assigned spot
    if assigned_spot is not None:
        release_spot(assigned_spot)
        print(f"Spot #{assigned_spot} is now released.")
    
    video_capture.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
