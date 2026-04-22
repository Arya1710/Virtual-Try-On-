import tkinter as tk 
from tkinter import messagebox
from tkinter import ttk
import os
import hashlib
import cv2
import mediapipe as mp
import numpy as np
import threading
from PIL import Image, ImageTk

# Hashing functions
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def hash_answer(answer):
    return hashlib.sha256(answer.encode()).hexdigest()

# Password strength checker
def password_strength(password):
    if len(password) < 6:
        return "Weak"
    elif len(password) < 10:
        return "Moderate"
    else:
        return "Strong"

# Registration function
def register():
    reg_window = tk.Toplevel(root)
    reg_window.title("Register")
    reg_window.geometry("400x400")
    reg_window.configure(bg="Light Yellow")
    
    tk.Label(reg_window, text="REGISTRATION PAGE", bg="Light Yellow", font=("Arial", 24)).pack(pady=10)
    tk.Label(reg_window, text="Username:", bg="Light Yellow", font=("Arial", 12)).pack(pady=10)
    reg_username_entry = tk.Entry(reg_window, font=("Arial", 12), bg="Light Blue")
    reg_username_entry.pack(pady=5)

    tk.Label(reg_window, text="Password:", bg="Light Yellow", font=("Arial", 12)).pack(pady=10)
    reg_password_entry = tk.Entry(reg_window, show="*", font=("Arial", 12), bg="Light Blue")
    reg_password_entry.pack(pady=5)

    tk.Label(reg_window, text="Security Question:", bg="Light Yellow", font=("Arial", 12)).pack(pady=10)
    
    # Security Questions Dropdown
    security_questions = [
        "Your birth year?",
        "Your favourite movie?",
        "Your school's name?",
        "Your age in 2004?",
        "Your nickname is?"
    ]
    reg_security_question_entry = ttk.Combobox(reg_window, values=security_questions, font=("Arial", 12), state='readonly')
    reg_security_question_entry.pack(pady=5)
    
    tk.Label(reg_window, text="Security Answer:", bg="Light Yellow", font=("Arial", 12)).pack(pady=10)
    reg_security_answer_entry = tk.Entry(reg_window, show="*", font=("Arial", 12), bg="Light Blue")
    reg_security_answer_entry.pack(pady=5)

    def check_strength(event):
        password = reg_password_entry.get()
        strength = password_strength(password)
        strength_label.config(text=f"Password Strength: {strength}")

    reg_password_entry.bind("<KeyRelease>", check_strength)
    strength_label = tk.Label(reg_window, text="", bg="Light Yellow", font=("Arial", 10))
    strength_label.pack(pady=5)

    def save_user():
        username = reg_username_entry.get()
        password = reg_password_entry.get()
        security_question = reg_security_question_entry.get()
        security_answer = reg_security_answer_entry.get()

        if username and password and security_question and security_answer:
            if password_strength(password) != "Strong":
                messagebox.showerror("Error", "Password is weak")
                return

            if not os.path.exists("users"):
                os.mkdir("users")
            with open(f"users/{username}.txt", "w") as file:
                file.write(hash_password(password) + '\n')
                file.write(security_question + '\n')
                file.write(hash_answer(security_answer) + '\n')
            messagebox.showinfo("Success", "User registered successfully!")
            reg_window.destroy()
        else:
            messagebox.showerror("Error", "All fields are required!")

    tk.Button(reg_window, text="Register", command=save_user, bg="Blue", fg="White", font=("Arial", 12)).pack(pady=20)


# Login function
def login():
    username = username_entry.get()
    password = password_entry.get()
    if username and password:
        try:
            with open(f"users/{username}.txt", "r") as file:
                lines = file.readlines()
                stored_password = lines[0].strip()
                if stored_password == hash_password(password):
                    messagebox.showinfo("Login Success", "Welcome!")
                    root.withdraw()
                    threading.Thread(target=run_opencv, daemon=True).start()
                else:
                    messagebox.showerror("Login Failed", "Invalid username or password")
        except FileNotFoundError:
            messagebox.showerror("Login Failed", "User not found")
    else:
        messagebox.showerror("Error", "Both fields are required!")

# Reset password function
def open_reset_window():
    reset_window = tk.Toplevel(root)
    reset_window.title("Forgot Password/Change Password")
    reset_window.geometry("400x400")
    reset_window.configure(bg="Light Pink")
    
    tk.Label(reset_window, text="CHANGE PASSWORD", bg="Light Pink", font=("Arial", 24)).pack(pady=10)
    tk.Label(reset_window, text="Username:", bg="Light Pink", font=("Arial", 12)).pack(pady=10)
    username_entry = tk.Entry(reset_window, font=("Arial", 12), bg="Light Blue")
    username_entry.pack(pady=5)

    tk.Label(reset_window, text="Security Answer:", bg="Light Pink", font=("Arial", 12)).pack(pady=10)
    security_answer_entry = tk.Entry(reset_window, show="*", font=("Arial", 12), bg="Light Blue")
    security_answer_entry.pack(pady=5)

    tk.Label(reset_window, text="New Password:", bg="Light Pink", font=("Arial", 12)).pack(pady=10)
    new_password_entry = tk.Entry(reset_window, show="*", font=("Arial", 12), bg="Light Blue")
    new_password_entry.pack(pady=5)

    def reset_password():
        username = username_entry.get()
        security_answer = security_answer_entry.get()
        new_password = new_password_entry.get()

        if username and security_answer and new_password:
            try:
                with open(f"users/{username}.txt", "r") as file:
                    lines = file.readlines()
                    stored_question = lines[1].strip()
                    stored_answer = lines[2].strip()

                if hash_answer(security_answer) == stored_answer:
                    with open(f"users/{username}.txt", "w") as file:
                        file.write(hash_password(new_password) + '\n')
                        file.write(stored_question + '\n')
                        file.write(stored_answer + '\n')
                    messagebox.showinfo("Success", "Password updated successfully!")
                    reset_window.destroy()
                else:
                    messagebox.showerror("Error", "Security answer is incorrect")
            except FileNotFoundError:
                messagebox.showerror("Error", "User not found")
        else:
            messagebox.showerror("Error", "All fields are required!")

    tk.Button(reset_window, text="Reset Password", command=reset_password, bg="Blue", fg="White", font=("Arial", 12)).pack(pady=20)

# OpenCV Virtual Try-On Function
def run_opencv():
    mp_face_detection = mp.solutions.face_detection
    mp_drawing = mp.solutions.drawing_utils

    cap = cv2.VideoCapture(0)

    imgFront_path = "BG.png"
    if not os.path.isfile(imgFront_path):
        print(f"Error: File '{imgFront_path}' not found.")
        cap.release()
        cv2.destroyAllWindows()
        return

    imgFront = cv2.imread(imgFront_path, cv2.IMREAD_UNCHANGED)

    has_alpha = imgFront.shape[2] == 4
    if not has_alpha:
        print("Warning: Sunglass image does not have an alpha channel.")

    def stop_tryon():
        cap.release()
        cv2.destroyAllWindows()
        messagebox.showinfo("Try-on Successful", "The Try-On is successful.")
        open_feedback_form()

    timer = threading.Timer(10, stop_tryon)
    timer.start()

    with mp_face_detection.FaceDetection(min_detection_confidence=0.5) as face_detection:
        while cap.isOpened():
            success, image = cap.read()
            if not success:
                print("Ignoring empty camera frame.")
                continue

            imageHeight, imageWidth, _ = image.shape
            results = face_detection.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))

            if results.detections:
                for detection in results.detections:
                    landmarks = {
                        'nose_tip': mp_face_detection.get_key_point(detection, mp_face_detection.FaceKeyPoint.NOSE_TIP),
                        'left_ear': mp_face_detection.get_key_point(detection, mp_face_detection.FaceKeyPoint.LEFT_EAR_TRAGION),
                        'right_ear': mp_face_detection.get_key_point(detection, mp_face_detection.FaceKeyPoint.RIGHT_EAR_TRAGION),
                        'left_eye': mp_face_detection.get_key_point(detection, mp_face_detection.FaceKeyPoint.LEFT_EYE),
                        'right_eye': mp_face_detection.get_key_point(detection, mp_face_detection.FaceKeyPoint.RIGHT_EYE)
                    }

                    if all(landmarks.values()):
                        pixel_coordinates = {key: mp_drawing._normalized_to_pixel_coordinates(lm.x, lm.y, imageWidth, imageHeight) for key, lm in landmarks.items()}
                        Left_Ear_x, Left_Ear_y = pixel_coordinates['left_ear']
                        Right_Ear_x, Right_Ear_y = pixel_coordinates['right_ear']
                        Nose_tip_x, Nose_tip_y = pixel_coordinates['nose_tip']

                        sunglass_width = int(abs(Left_Ear_x - Right_Ear_x) + 60)
                        sunglass_height = int((imgFront.shape[0] / imgFront.shape[1]) * sunglass_width)
                        imgFront_resized = cv2.resize(imgFront, (sunglass_width, sunglass_height), None, 0.3, 0.3)

                        hf, wf, cf = imgFront_resized.shape
                        hb, wb, cb = image.shape

                        y_adjust = int(sunglass_height / 2)
                        x_adjust = int(sunglass_width / 2)

                        pos = [Nose_tip_x - x_adjust, Nose_tip_y - y_adjust]
                        pos[0] = max(pos[0], 0)
                        pos[1] = max(pos[1], 0)
                        pos[0] = min(pos[0], wb - sunglass_width)
                        pos[1] = min(pos[1], hb - sunglass_height)

                        if has_alpha:
                            mask = imgFront_resized[:, :, 3]
                            maskBGRA = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGRA)
                            maskBGR = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
                            imgRGBA = cv2.bitwise_and(imgFront_resized, maskBGRA)
                            imgRGB = cv2.cvtColor(imgRGBA, cv2.COLOR_BGRA2BGR)
                        else:
                            imgRGB = imgFront_resized

                        imgMaskFull = np.zeros((hb, wb, cb), np.uint8)
                        imgMaskFull2 = np.ones((hb, wb, cb), np.uint8) * 255

                        imgMaskFull[pos[1]:pos[1] + hf, pos[0]:pos[0] + wf, :] = imgRGB
                        if has_alpha:
                            maskBGRInv = cv2.bitwise_not(maskBGR)
                            imgMaskFull2[pos[1]:pos[1] + hf, pos[0]:pos[0] + wf, :] = maskBGRInv

                        image = cv2.bitwise_and(image, imgMaskFull2)
                        image = cv2.bitwise_or(image, imgMaskFull)

            cv2.imshow('Sunglass Effect', image)
            if cv2.waitKey(1) & 0xFF == 27:  # Press 'ESC' to exit
                break

    cap.release()
    cv2.destroyAllWindows()

# Feedback Form Function
def open_feedback_form():
    feedback_window = tk.Toplevel(root)
    feedback_window.title("Feedback Form")
    feedback_window.geometry("500x500")
    feedback_window.configure(bg="Light Blue")

    def submit_feedback():
        username = entry_username.get()
        rating = entry_rating.get()
        remarks = text_remarks.get("1.0", tk.END).strip()

        if not username or not rating or not remarks:
            messagebox.showwarning("Input Error", "Please fill in all fields.")
            return

        if not rating.isdigit() or not (1 <= int(rating) <= 5):
            messagebox.showwarning("Input Error", "Rating must be a number between 1 and 5.")
            return

        directory = "feedback"
        if not os.path.exists(directory):
            os.makedirs(directory)

        filename = os.path.join(directory, f"{username}_feedback.txt")

        if os.path.exists(filename):
            if not messagebox.askyesno("File Exists", f"The file {filename} already exists. Do you want to overwrite it?"):
                return

        try:
            with open(filename, "w") as file:
                file.write(f"Username: {username}\n")
                file.write(f"Rating: {rating}\n")
                file.write(f"Remarks: {remarks}\n")
        except IOError as e:
            messagebox.showerror("File Error", f"An error occurred while saving the file: {e}")
            return

        entry_username.delete(0, tk.END)
        entry_rating.delete(0, tk.END)
        text_remarks.delete("1.0", tk.END)

        messagebox.showinfo("Success", "Thank You For Your Feedback!")
        feedback_window.destroy()
        confirm_logout()

    tk.Label(feedback_window, text="FEEDBACK FORM", font=("Arial", 24)).pack(pady=10)
    tk.Label(feedback_window, text="Username:", bg="Light Blue", font=("Arial", 12)).pack(pady=5)
    entry_username = tk.Entry(feedback_window, font=("Arial", 12))
    entry_username.pack(pady=5)

    tk.Label(feedback_window, text="Rating (1-5):", bg="Light Blue", font=("Arial", 12)).pack(pady=5)
    entry_rating = tk.Entry(feedback_window, font=("Arial", 12))
    entry_rating.pack(pady=5)

    tk.Label(feedback_window, text="Remarks:", bg="Light Blue", font=("Arial", 12)).pack(pady=5)
    text_remarks = tk.Text(feedback_window, height=5, width=40, font=("Arial", 12))
    text_remarks.pack(pady=5)

    tk.Button(feedback_window, text="Submit", command=submit_feedback, bg="Blue", fg="White", font=("Arial", 12)).pack(pady=50)

# Logout Confirmation Function
def confirm_logout():
    logout_window = tk.Toplevel(root)
    logout_window.title("Logout Confirmation")
    logout_window.geometry("300x200")
    logout_window.configure(bg="Light Yellow")

    tk.Label(logout_window, text="You have successfully submitted your feedback!", bg="Light Yellow", font=("Arial", 12)).pack(pady=10)
    tk.Label(logout_window, text="Do you want to logout?", bg="Light Yellow", font=("Arial", 12)).pack(pady=10)

    def logout_action():
        logout_window.destroy()
        logout()

    tk.Button(logout_window, text="Yes", command=logout_action, bg="Green", fg="White", font=("Arial", 12)).pack(pady=5)
    tk.Button(logout_window, text="No", command=logout_window.destroy, bg="Red", fg="White", font=("Arial", 12)).pack(pady=5)

# Logout Function
def logout():
    root.deiconify()
    username_entry.delete(0, tk.END)
    password_entry.delete(0, tk.END)

# Main application
root = tk.Tk()
root.title("Login Page")
root.geometry("{0}x{1}+0+0".format(root.winfo_screenwidth(), root.winfo_screenheight()))

# Load the background image
background_image = Image.open("back.jpg")  # Ensure this file exists in your working directory
background_image = background_image.resize((root.winfo_screenwidth(), root.winfo_screenheight()))
bg = ImageTk.PhotoImage(background_image)
background_label = tk.Label(root, image=bg)
background_label.place(x=0, y=0, relwidth=1, relheight=1)
tk.Label(root, text="Virtual Try On", font=("Arial", 32), bg="Light Blue", fg="Black").pack(pady=10)
tk.Label(root, text="Login Page", font=("Arial", 24), bg="Light Blue", fg="Black").pack(pady=50)
tk.Label(root, text="Username:", font=("Arial", 14), bg="Black", fg="white").pack(pady=10)
username_entry = tk.Entry(root, font=("Arial", 14), bg="White")
username_entry.pack(pady=10, ipadx=50)
tk.Label(root, text="Password:", font=("Arial", 14), bg="Black", fg="white").pack(pady=10)
password_entry = tk.Entry(root, show="*", font=("Arial", 14), bg="White")
password_entry.pack(pady=10, ipadx=50)
tk.Button(root, text="Login", font=("Arial", 14), bg="Light Blue", command=login).pack(pady=20)
tk.Button(root, text="Register", font=("Arial", 14), bg="Light Blue", command=register).pack(pady=10)
tk.Button(root, text="Forgot Password/Change Password", font=("Arial", 14), bg="Light Blue", command=open_reset_window).pack(pady=10)
root.mainloop()
