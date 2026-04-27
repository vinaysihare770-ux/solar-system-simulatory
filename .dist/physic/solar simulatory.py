import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.widgets import Slider, Button

# ---------------- SETTINGS ---------------- #
G = 0.001

bodies = {
    "Sun": {"mass": 1000, "pos": np.array([0.,0.,0.]), "vel": np.array([0.,0.,0.]), "color": "yellow", "size": 80},
    "Earth": {"mass": 10, "pos": np.array([2.,0.,0.]), "vel": np.array([0.,0.8,0.2]), "color": "blue", "size": 30},
    "Moon": {"mass": 1, "pos": np.array([2.3,0.,0.]), "vel": np.array([0.,1.1,0.3]), "color": "white", "size": 10},
    "Mars": {"mass": 5, "pos": np.array([3.,0.,0.]), "vel": np.array([0.,0.6,0.1]), "color": "red", "size": 20},
    "Jupiter": {"mass": 50, "pos": np.array([4.,0.,0.]), "vel": np.array([0.,0.4,0.05]), "color": "orange", "size": 50},
    "Saturn": {"mass": 40, "pos": np.array([5.,0.,0.]), "vel": np.array([0.,0.35,0.05]), "color": "gold", "size": 45},
}

# ---------------- SETUP ---------------- #
fig = plt.figure(figsize=(10,10))
ax = fig.add_subplot(111, projection='3d')
plt.subplots_adjust(bottom=0.2)

ax.set_facecolor("black")
fig.patch.set_facecolor("black")

ax.set_xlim(-6,6)
ax.set_ylim(-6,6)
ax.set_zlim(-6,6)

# 🌟 Stars
stars = np.random.uniform(-6,6,(300,3))
ax.scatter(stars[:,0], stars[:,1], stars[:,2], s=1, color="white", alpha=0.6)

# ---------------- VISUALS ---------------- #
dots = {}
trails = {}
lines = {}

for name, body in bodies.items():
    dot = ax.scatter([],[],[], color=body["color"], s=body["size"])
    dots[name] = dot

    trails[name] = []
    line, = ax.plot([],[],[], color=body["color"], alpha=0.4)
    lines[name] = line

# ---------------- CONTROLS ---------------- #
speed = 1
paused = False

ax_slider = plt.axes([0.25, 0.1, 0.5, 0.03])
slider = Slider(ax_slider, 'Speed', 0.1, 5, valinit=1)

def update_speed(val):
    global speed
    speed = slider.val

slider.on_changed(update_speed)

ax_btn = plt.axes([0.8, 0.1, 0.1, 0.05])
btn = Button(ax_btn, 'Pause')

def toggle(event):
    global paused
    paused = not paused
    btn.label.set_text("Play" if paused else "Pause")

btn.on_clicked(toggle)

# 🎮 CAMERA CONTROL (game-like)
angle = [30, 30]

def on_key(event):
    if event.key == 'w':
        angle[0] += 5
    elif event.key == 's':
        angle[0] -= 5
    elif event.key == 'a':
        angle[1] -= 5
    elif event.key == 'd':
        angle[1] += 5

fig.canvas.mpl_connect('key_press_event', on_key)

# ---------------- PHYSICS ---------------- #
def gravity():
    for name1, b1 in bodies.items():
        force = np.zeros(3)
        for name2, b2 in bodies.items():
            if name1 == name2: continue

            r = b2["pos"] - b1["pos"]
            dist = np.linalg.norm(r) + 1e-5
            f = G * b1["mass"] * b2["mass"] / dist**2
            force += f * (r/dist)

        acc = force / b1["mass"]
        b1["vel"] += acc * speed

# ---------------- UPDATE ---------------- #
def update(frame):
    if paused:
        return []

    gravity()

    artists = []

    for name, b in bodies.items():
        b["pos"] += b["vel"] * speed

        x,y,z = b["pos"]

        dots[name]._offsets3d = ([x],[y],[z])

        # trail
        trails[name].append([x,y,z])
        trails[name] = trails[name][-100:]

        trail_arr = np.array(trails[name])
        lines[name].set_data(trail_arr[:,0], trail_arr[:,1])
        lines[name].set_3d_properties(trail_arr[:,2])

        artists.extend([dots[name], lines[name]])

    # 🎮 camera rotate
    ax.view_init(elev=angle[0], azim=angle[1])

    return artists

# ---------------- RUN ---------------- #
ani = FuncAnimation(fig, update, interval=30)

plt.title("🌌 3D SPACE ENGINE 🚀 (WASD to rotate)", color="cyan")
plt.show()