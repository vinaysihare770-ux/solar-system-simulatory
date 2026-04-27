import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Slider, Button

class CelestialBody:
    def __init__(self, ax, name, r, period, color, size, parent=None, trail_length=200):
        self.name = name
        self.r = r                  # Orbital radius
        self.period = period        # Orbital period
        self.color = color
        self.size = size
        self.parent = parent        # For moons orbiting planets
        self.trail_length = trail_length
        self.angle = np.random.uniform(0, 2 * np.pi) # Random starting position
        
        # Current position
        self.x = 0
        self.y = 0
        
        # History for trails
        self.trail_x = []
        self.trail_y = []
        
        # Matplotlib elements
        self.dot, = ax.plot([], [], 'o', color=self.color, markersize=self.size, zorder=5)
        self.trail_line, = ax.plot([], [], color=self.color, alpha=0.3, linewidth=1.2, zorder=3)
        self.label = ax.text(0, 0, self.name, color="white", fontsize=8, zorder=6)
        
        # Orbit Path
        if self.parent is None:
            orbit = plt.Circle((0, 0), self.r, fill=False, linestyle="dotted", color="white", alpha=0.15, zorder=2)
            ax.add_patch(orbit)
            
        # Saturn's Ring
        self.has_ring = (self.name == "Saturn")
        if self.has_ring:
            self.ring = plt.Circle((0, 0), 0.25, color="gold", fill=False, linewidth=2, alpha=0.7, zorder=4)
            ax.add_patch(self.ring)

    def update_position(self, time_step, speed_multiplier):
        # Calculate angular speed (avoid division by zero for the Sun)
        if self.period != 0:
            angular_speed = (2 * np.pi) / self.period
            self.angle += angular_speed * time_step * speed_multiplier

        # Determine center of orbit (Parent's position or Sun at 0,0)
        center_x = self.parent.x if self.parent else 0
        center_y = self.parent.y if self.parent else 0

        # Calculate new coordinates
        self.x = center_x + self.r * np.cos(self.angle)
        self.y = center_y + self.r * np.sin(self.angle)

        # Update visuals
        self.dot.set_data([self.x], [self.y])
        self.label.set_position((self.x + 0.1, self.y + 0.1))

        # Update trail
        if self.period != 0: # Don't draw trail for the Sun
            self.trail_x.append(self.x)
            self.trail_y.append(self.y)
            
            if len(self.trail_x) > self.trail_length:
                self.trail_x.pop(0)
                self.trail_y.pop(0)
                
            self.trail_line.set_data(self.trail_x, self.trail_y)

        # Update Saturn's ring position
        if self.has_ring:
            self.ring.center = (self.x, self.y)

    def get_artists(self):
        artists = [self.dot, self.label, self.trail_line]
        if self.has_ring:
            artists.append(self.ring)
        return artists

# --- Main Setup ---
fig, ax = plt.subplots(figsize=(10, 8))
plt.subplots_adjust(bottom=0.25) # Make room for UI controls

# Space styling
ax.set_facecolor("#050510") # Deep space blue-black
fig.patch.set_facecolor("#050510")
ax.set_xlim(-4.5, 4.5)
ax.set_ylim(-4.5, 4.5)
ax.set_aspect('equal')
ax.axis("off") # Hide axes for a cleaner look

# ⭐ Advanced Stars background (Layered for depth)
np.random.seed(42)
for alpha, size, count in [(0.3, 0.5, 150), (0.6, 1.0, 100), (0.9, 1.5, 50)]:
    ax.scatter(np.random.uniform(-4.5, 4.5, count), 
               np.random.uniform(-4.5, 4.5, count), 
               color="white", s=size, alpha=alpha, zorder=1)

# 🎬 Stylish Title
plt.title("🌌 Advanced Solar System Simulator 🚀", color="cyan", fontsize=16, fontweight='bold', pad=20)

# --- Create Celestial Bodies ---
bodies = []

# Sun
sun = CelestialBody(ax, "Sun", 0, 0, 'yellow', 15)
bodies.append(sun)

# Planets (Adjusted radiuses to fit the screen)
mercury = CelestialBody(ax, "Mercury", 0.5, 88, "#A8A8A8", 4)
venus = CelestialBody(ax, "Venus", 0.8, 225, "#E2A76F", 6)
earth = CelestialBody(ax, "Earth", 1.2, 365, "#4B90E2", 6)
mars = CelestialBody(ax, "Mars", 1.6, 687, "#E74C3C", 5)
jupiter = CelestialBody(ax, "Jupiter", 2.3, 4333, "#C88B3A", 10, trail_length=400)
saturn = CelestialBody(ax, "Saturn", 3.0, 10759, "#E6C27A", 8, trail_length=500)
uranus = CelestialBody(ax, "Uranus", 3.6, 30687, "#76D7EA", 7, trail_length=600)
neptune = CelestialBody(ax, "Neptune", 4.1, 60190, "#2980B9", 7, trail_length=700)

# Earth's Moon (Orbits Earth!)
moon = CelestialBody(ax, "", 0.15, 27.3, "white", 2, parent=earth, trail_length=50)

bodies.extend([mercury, venus, earth, moon, mars, jupiter, saturn, uranus, neptune])

# --- Interactive UI Controls ---
is_paused = False
time_step = 1

# Speed Slider
ax_slider = plt.axes([0.2, 0.1, 0.6, 0.03], facecolor='gray')
speed_slider = Slider(ax_slider, 'Speed', 1.0, 50.0, valinit=10.0, valstep=1.0, color='cyan')

# Play/Pause Button
ax_button = plt.axes([0.45, 0.03, 0.1, 0.04])
pause_button = Button(ax_button, 'Pause', color='gray', hovercolor='lightgray')

def toggle_pause(event):
    global is_paused
    is_paused = not is_paused
    pause_button.label.set_text('Play' if is_paused else 'Pause')

pause_button.on_clicked(toggle_pause)

# --- Animation Loop ---
def update(frame):
    if is_paused:
        return [artist for body in bodies for artist in body.get_artists()]
        
    current_speed = speed_slider.val
    
    # Update Earth first so the Moon can follow it properly
    earth.update_position(time_step, current_speed)
    
    all_artists = []
    for body in bodies:
        if body != earth: # Earth already updated
            body.update_position(time_step, current_speed)
        all_artists.extend(body.get_artists())
        
    return all_artists

ani = FuncAnimation(fig, update, frames=2000, interval=30, blit=True)

plt.show()