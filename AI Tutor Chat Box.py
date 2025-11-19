import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import requests
import subprocess
import os
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler


# -------------------------------
# GLOBAL VARIABLES
# -------------------------------

API_URL = "http://localhost:1234/v1/chat/completions"  # LM Studio
dataset = None
model = None
scaler = None


# ============================================================
# FUNCTION: LOAD CSV USING FILE PICKER
# ============================================================
def load_csv():
    global dataset

    file_path = filedialog.askopenfilename(
        title="Select CSV Dataset",
        filetypes=[("CSV Files", "*.csv")]
    )

    if not file_path:
        return

    try:
        dataset = pd.read_csv(file_path)
        chat_box.insert(tk.END, f"AI Tutor: Loaded dataset from: {file_path}\n")
        chat_box.insert(tk.END, f"AI Tutor: Columns detected: {list(dataset.columns)}\n\n")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to load CSV: {e}")


# ============================================================
# FUNCTION: TRAIN ML MODEL (Task 2 - Data Pipeline + Model)
# ============================================================
def train_model():
    global dataset, model, scaler

    if dataset is None:
        chat_box.insert(tk.END, "AI Tutor: Please load a CSV dataset first.\n\n")
        return

    try:
        # Very simple ML pipeline:
        # Predict last column using all other columns
        X = dataset.iloc[:, :-1]
        y = dataset.iloc[:, -1]

        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42
        )

        model = LinearRegression()
        model.fit(X_train, y_train)

        chat_box.insert(tk.END,
                        "AI Tutor: ML model trained successfully.\n"
                        "It predicts the LAST column using other numerical columns.\n\n")

    except Exception as e:
        chat_box.insert(tk.END, f"AI Tutor: Error training model: {e}\n\n")


# ============================================================
# FUNCTION: AI ASKED FOR PREDICTION
# ============================================================
def run_prediction(user_input):
    global model, scaler, dataset

    if model is None:
        chat_box.insert(tk.END, "AI Tutor: Please train the model first.\n\n")
        return

    try:
        numbers = [float(n) for n in user_input.split() if n.replace('.', '', 1).isdigit()]
        if len(numbers) != dataset.shape[1] - 1:
            chat_box.insert(tk.END,
                            f"AI Tutor: This model requires {dataset.shape[1] - 1} input values.\n\n")
            return

        scaled = scaler.transform([numbers])
        pred = model.predict(scaled)[0]

        chat_box.insert(tk.END, f"AI Tutor: Prediction result = {pred:.4f}\n\n")

    except Exception as e:
        chat_box.insert(tk.END, f"AI Tutor: Prediction error: {e}\n\n")


# ============================================================
# MAIN AI CHAT + COMMAND HANDLING
# ============================================================
def send_message():
    user_input = entry.get()
    chat_box.insert(tk.END, "You: " + user_input + "\n")
    entry.delete(0, tk.END)

    lower = user_input.lower()

    # -------------------------------------
    # COMMAND: OPEN SPOTIFY
    # -------------------------------------
    if "spotify" in lower:
        chat_box.insert(tk.END, "AI Tutor: Trying to open Spotify...\n")

        try:
            subprocess.Popen(["explorer.exe", "spotify:"])
            chat_box.insert(tk.END, "AI Tutor: Opening Spotify...\n\n")
            return
        except:
            pass

        path = os.path.join(os.environ["APPDATA"], "Spotify", "Spotify.exe")
        if os.path.exists(path):
            subprocess.Popen(path)
            chat_box.insert(tk.END, "AI Tutor: Opening Spotify desktop...\n\n")
            return

        chat_box.insert(tk.END, "AI Tutor: Spotify not installed.\n\n")
        return

    # -------------------------------------
    # COMMAND: TRAIN MODEL
    # -------------------------------------
    if "train model" in lower or "learn dataset" in lower:
        train_model()
        return

    # -------------------------------------
    # COMMAND: PREDICT
    # -------------------------------------
    if "predict" in lower or "estimate" in lower:
        run_prediction(user_input)
        return

    # -------------------------------------
    # COMMAND: DATA ANALYSIS
    # -------------------------------------
    if "summary" in lower or "describe" in lower or "analysis" in lower:
        if dataset is None:
            chat_box.insert(tk.END, "AI Tutor: Load a CSV first.\n\n")
        else:
            chat_box.insert(tk.END, "AI Tutor: Dataset Summary:\n")
            chat_box.insert(tk.END, str(dataset.describe()) + "\n\n")
        return

    # -------------------------------------
    # NORMAL CHAT REPLY FROM LM STUDIO
    # -------------------------------------
    payload = {
        "model": "local-model",
        "messages": [{"role": "user", "content": user_input}]
    }

    try:
        response = requests.post(API_URL, json=payload)
        reply = response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        reply = f"(LM Studio API error: {e})"

    chat_box.insert(tk.END, "AI Tutor: " + reply + "\n\n")


# ============================================================
# GUI LAYOUT
# ============================================================
window = tk.Tk()
window.title("AI Tutor Chatbot")
window.geometry("600x650")

chat_box = tk.Text(window, wrap="word", font=("Arial", 12))
chat_box.pack(pady=10, fill="both", expand=True)

entry = tk.Entry(window, width=45, font=("Arial", 12))
entry.pack(side="left", padx=10, pady=10)

send_btn = tk.Button(window, text="Send", command=send_message, font=("Arial", 12))
send_btn.pack(side="right", padx=10, pady=10)

load_btn = tk.Button(window, text="Load CSV", command=load_csv, font=("Arial", 11))
load_btn.pack(pady=5)

window.mainloop()
