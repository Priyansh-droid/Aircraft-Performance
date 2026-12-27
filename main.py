import tkinter as tk
from PIL import Image, ImageTk
import trimesh
import io
import os
from aircraft_performance_module import F22, Su57, compute_performance


# ---------- Model Path Setter ----------
def modelPathSetter(ordernum):
    modelPathslist = [
        "D:\\Projects\\aircraft_performance\\su-57-sukhoi-fighter-jet-t-50-pak-fa-1.snapshot.2\\su 57 s.stl",
        "D:\\Projects\\aircraft_performance\\f-22-raptor-fighter-jet-free\\F22Raptor.stl"
    ]
    return modelPathslist[ordernum]

# ---------- Help for Formulas ----------
def formulasUsed():
    file_path = "D:\\Projects\\aircraft_performance\\formulas used.docx"
    os.startfile(file_path)

# ---------- Window Setup ----------
root = tk.Tk()
root.title("Aircraft Performance Analysis")
root.geometry("1300x750")
root.configure(bg="#f0f0f0")

# Frames
# --- Main container frame for top-level layout ---
main_frame = tk.Frame(root, bg="#f0f0f0")
main_frame.pack(fill="both", expand=True)

# --- Left frame ---
left_frame = tk.Frame(main_frame, bg="#e8e8e8", relief="groove", bd=2, width=300)
left_frame.pack(side="left", fill="y", padx=5, pady=5)

# --- Center frame (for model and sliders) ---
center_frame = tk.Frame(main_frame, bg="#ffffff")
center_frame.pack(side="left", fill="both", expand=True, padx=(5,0), pady=5)

# --- Content frame (for 3D model preview) ---
content_frame = tk.Frame(center_frame, bg="#ffffff", relief="groove", bd=2)
content_frame.pack(side="top", fill="both", expand=True, padx=5, pady=(5, 0))

# --- Right frame (for output results) ---
right_frame = tk.Frame(main_frame, bg="#ffffff", relief="groove", bd=2, width=420)
right_frame.pack(side="right", fill="both", expand=False, padx=(0, 10), pady=5)
right_frame.config(width=420)

# --- Bottom frame (for sliders) ---
bottom_frame = tk.Frame(center_frame, bg="#d9d9d9", relief="ridge", bd=2, height=120)
bottom_frame.pack(side="bottom", fill="x", padx=5, pady=5)
bottom_frame.config(height=180)
bottom_frame.pack_propagate(False)

# ---------- Global Aircraft Data ----------
aircraft = F22
ordernum = 1


# ---------- Left Frame ----------
def update_left_frame():
    """Display aircraft constants."""
    for widget in left_frame.winfo_children():
        widget.destroy()

    tk.Label(left_frame, text="Aircraft Constants", font=("Arial", 14, "bold"), bg="#e8e8e8").pack(pady=10)
    tk.Label(left_frame, text=f"{aircraft['name']}", font=("Arial", 12, "bold"), bg="#e8e8e8").pack(pady=5)

    for k, v in aircraft.items():
        if k != 'name':
            tk.Label(left_frame, text=f"{k}: {v}", anchor="w", bg="#e8e8e8",
                     font=("Consolas", 10)).pack(fill="x", padx=10)


# ---------- Model Preview + 3D Viewer ----------
def loadModel(ordnum):
    """Load and preview STL model."""
    global ordernum, aircraft
    ordernum = ordnum
    aircraft = F22 if ordernum == 1 else Su57

    update_left_frame()
    update_results()

    # Clear previous preview
    for widget in content_frame.winfo_children():
        widget.destroy()

    # Load STL
    mesh = trimesh.load(modelPathSetter(ordnum))
    scene = mesh.scene()
    png = scene.save_image(resolution=(400, 400))
    image = Image.open(io.BytesIO(png))
    tk_img = ImageTk.PhotoImage(image)

    lbl = tk.Label(content_frame, image=tk_img, bg="#ffffff")
    lbl.image = tk_img
    lbl.pack(pady=10)

    btn = tk.Button(content_frame, text="Open 3D Viewer", command=lambda: mesh.show(),
                    font=("Arial", 10, "bold"), bg="#0047AB", fg="white", relief="raised")
    btn.pack(pady=10)


# ---------- Sliders ----------
slider_vars = {}

def create_slider(name, from_, to_, init, step=0.01):
    """Create a labeled slider."""
    frame = tk.Frame(bottom_frame, bg="#d9d9d9")
    frame.pack(side="left", fill="y", expand=True, padx=10, pady=10)

    label = tk.Label(frame, text=name, font=("Arial", 10, "bold"), bg="#d9d9d9")
    label.pack()

    var = tk.DoubleVar(value=init)
    slider = tk.Scale(frame, from_=from_, to=to_, orient="horizontal", variable=var,
                      resolution=step, bg="#d9d9d9", length=180, command=lambda e: update_results())
    slider.pack()

    slider_vars[name] = var


create_slider("Velocity", 100, 600, 350, 1)
create_slider("Altitude", 0, 15000, 5000, 100)
create_slider("C_D0", 0.01, 0.05, 0.025, 0.001)
create_slider("K", 0.03, 0.07, 0.045, 0.001)
create_slider("W/S", 2000, 7000, 4000, 50)
create_slider("T/W", 0.2, 1.2, 0.8, 0.05)


# ---------- Right Frame (Outputs) ----------
def update_results():
    """Recalculate and update output values."""
    CD0 = slider_vars["C_D0"].get()
    K = slider_vars["K"].get()
    h = slider_vars["Altitude"].get()

    results = compute_performance(aircraft, CD0=CD0, K=K, h=h)

    for widget in right_frame.winfo_children():
        widget.destroy()

    tk.Label(right_frame, text="Performance Results",
             font=("Arial", 14, "bold"), bg="#ffffff").pack(pady=10)

    for k, v in results.items():
        tk.Label(right_frame, text=f"{k}: {v:.2f}",
                 font=("Consolas", 10), bg="#ffffff", anchor="w").pack(fill="x", padx=20)


# ---------- Menu Bar ----------
menubar = tk.Menu(root)

fileMenu = tk.Menu(menubar, tearoff=0, font=("MV Poli", 10))
menubar.add_cascade(label="File", menu=fileMenu)
fileMenu.add_command(label="Exit", command=quit, compound="left")

modelsMenu = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(label="Models", menu=modelsMenu)
modelsMenu.add_command(label="Sukhoi Su-57", command=lambda: loadModel(0))
modelsMenu.add_command(label="F-22 Raptor", command=lambda: loadModel(1))

helpMenu = tk.Menu(menubar, tearoff=0, font=("MV Poli", 10))
menubar.add_cascade(label="Help", menu=helpMenu)
helpMenu.add_command(label="Formulas", command=formulasUsed, compound="left")

root.config(menu=menubar)


# ---------- Initialize ----------
loadModel(1)
update_left_frame()
update_results()

root.mainloop()
