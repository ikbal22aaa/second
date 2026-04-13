import tkinter as tk
from tkinter import messagebox
class RobotWorld:
    def __init__(self, root):
        self.root = root
        self.root.title("Robot Suiveur de Murs - TP Agent Réactif")
        self.root.geometry("800x700")
        
        self.grid_size = 10
        self.cell_size = 50
        self.robot_pos = [2, 2]  
        
        self.walls = self.create_exact_tp_walls()
        
        self.directions = ['est', 'sud', 'ouest', 'nord']
        self.direction_vectors = {
            'est': (1, 0),
            'sud': (0, 1),
            'ouest': (-1, 0),
            'nord': (0, -1)
        }
        
        self.path = [tuple(self.robot_pos)]
        
        self.setup_gui()
        
        self.run_robot()
    
    def create_exact_tp_walls(self):
        walls = set()
        
        for x in range(2, 9):
            walls.add((x, 8))
        
        for y in range(3, 9):
            walls.add((8, y))
        
        for x in range(2, 6):
            walls.add((x, 3))
        
        for x in range(6, 9):
            walls.add((x, 5))
        
        for y in range(3, 6):
            walls.add((3, y))
        
        
        for x in range(4, 7):
            walls.add((x, 6))
        
        return walls
    
    def setup_gui(self):
        
        canvas_frame = tk.Frame(self.root)
        canvas_frame.pack(pady=10)
        
        
        self.canvas = tk.Canvas(
            canvas_frame,
            width=self.grid_size * self.cell_size,
            height=self.grid_size * self.cell_size,
            bg='white'
        )
        self.canvas.pack()
        
        info_frame = tk.Frame(self.root)
        info_frame.pack(pady=10)
        
        self.info_label = tk.Label(
            info_frame,
            text="Robot en cours d'exécution...",
            font=('Arial', 12)
        )
        self.info_label.pack()
        
        sensors_frame = tk.Frame(self.root)
        sensors_frame.pack(pady=10)
        
        tk.Label(sensors_frame, text="Capteurs:", font=('Arial', 10, 'bold')).pack()
        
        self.sensors_text = tk.Text(sensors_frame, height=3, width=50)
        self.sensors_text.pack()
        
        control_frame = tk.Frame(self.root)
        control_frame.pack(pady=10)
        
        self.step_button = tk.Button(
            control_frame,
            text="Pas à pas",
            command=self.step_robot,
            state='normal'
        )
        self.step_button.pack(side=tk.LEFT, padx=5)
        
        self.auto_button = tk.Button(
            control_frame,
            text="Auto",
            command=self.toggle_auto,
            state='normal'
        )
        self.auto_button.pack(side=tk.LEFT, padx=5)
        
        self.reset_button = tk.Button(
            control_frame,
            text="Reset",
            command=self.reset_robot,
            state='normal'
        )
        self.reset_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_path_button = tk.Button(
            control_frame,
            text="Effacer chemin",
            command=self.clear_path,
            state='normal'
        )
        self.clear_path_button.pack(side=tk.LEFT, padx=5)
        
        self.auto_mode = False
        self.draw_grid()
    
    def draw_grid(self):
        self.canvas.delete("all")
        
        for i in range(self.grid_size):
            self.canvas.create_line(
                i * self.cell_size, 0,
                i * self.cell_size, self.grid_size * self.cell_size,
                fill='gray'
            )
            self.canvas.create_line(
                0, i * self.cell_size,
                self.grid_size * self.cell_size, i * self.cell_size,
                fill='gray'
            )
        
        for x, y in self.walls:
            self.canvas.create_rectangle(
                x * self.cell_size, y * self.cell_size,
                (x + 1) * self.cell_size, (y + 1) * self.cell_size,
                fill='black',
                outline='black'
            )
        
        start_idx = max(0, len(self.path) - 500)
        for i in range(start_idx, len(self.path) - 1):
            x1, y1 = self.path[i]
            x2, y2 = self.path[i + 1]
            self.canvas.create_line(
                x1 * self.cell_size + self.cell_size // 2,
                y1 * self.cell_size + self.cell_size // 2,
                x2 * self.cell_size + self.cell_size // 2,
                y2 * self.cell_size + self.cell_size // 2,
                fill='blue',
                width=2,
                dash=(4, 2)
            )
        
        x, y = self.robot_pos
        self.canvas.create_oval(
            x * self.cell_size + 15,
            y * self.cell_size + 15,
            (x + 1) * self.cell_size - 15,
            (y + 1) * self.cell_size - 15,
            fill='black'
        )
        
        self.canvas.create_oval(
            x * self.cell_size + 15,
            y * self.cell_size + 15,
            (x + 1) * self.cell_size - 15,
            (y + 1) * self.cell_size - 15,
            outline='white',
            width=2
        )
    
    def get_sensors(self):
        x, y = self.robot_pos
        sensors = {
            'n': False,   
            'ne': False, 
            'e': False,   
            'se': False,  
            's': False,   
            'so': False,  
            'o': False,   
            'no': False   
        }
        
        directions = {
            'n': (0, -1),
            'ne': (1, -1),
            'e': (1, 0),
            'se': (1, 1),
            's': (0, 1),
            'so': (-1, 1),
            'o': (-1, 0),
            'no': (-1, -1)
        }
        
        for sensor, (dx, dy) in directions.items():
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.grid_size and 0 <= ny < self.grid_size:
                if (nx, ny) in self.walls:
                    sensors[sensor] = True
        
        return sensors
    
    def compute_characteristics(self, sensors):
        
        x1 = sensors['n'] or sensors['ne']  
        x2 = sensors['e'] or sensors['se']  
        x3 = sensors['s'] or sensors['so']  
        x4 = sensors['o'] or sensors['no']  
        
        return x1, x2, x3, x4
    
    def apply_rules(self, sensors):
        x1, x2, x3, x4 = self.compute_characteristics(sensors)
        
        if x1 and not x2:
            return 'est'
        
        if x2 and not x3:
            return 'sud'
        
        if x3 and not x4:
            return 'ouest'
        
        if x4 and not x1:
            return 'nord'
        
        return 'nord'
    
    def move_robot(self, direction):
        dx, dy = self.direction_vectors[direction]
        new_x = self.robot_pos[0] + dx
        new_y = self.robot_pos[1] + dy
        
        if (0 <= new_x < self.grid_size and 
            0 <= new_y < self.grid_size and 
            (new_x, new_y) not in self.walls):
            self.robot_pos = [new_x, new_y]
            self.path.append(tuple(self.robot_pos))
            return True
        return False
    
    def update_display(self, sensors, action):
        x1, x2, x3, x4 = self.compute_characteristics(sensors)
        
        sensors_text = (
            f"Capteurs: N={int(sensors['n'])} NE={int(sensors['ne'])} "
            f"E={int(sensors['e'])} SE={int(sensors['se'])}\n"
            f"          S={int(sensors['s'])} SO={int(sensors['so'])} "
            f"O={int(sensors['o'])} NO={int(sensors['no'])}\n"
            f"Caractéristiques: x1={int(x1)} x2={int(x2)} x3={int(x3)} x4={int(x4)} "
            f"=> Action: {action}\n"
            f"Pas total: {len(self.path)}"
        )
        
        self.sensors_text.delete(1.0, tk.END)
        self.sensors_text.insert(1.0, sensors_text)
        
        self.info_label.config(text=f"Position: {self.robot_pos} - Action: {action} - Pas: {len(self.path)}")
        self.draw_grid()
    
    def step_robot(self):
        sensors = self.get_sensors()
        action = self.apply_rules(sensors)
        self.move_robot(action)
        self.update_display(sensors, action)
    
    def toggle_auto(self):
        if self.auto_mode:
            self.auto_mode = False
            self.auto_button.config(text="Auto")
        else:
            self.auto_mode = True
            self.auto_button.config(text="Stop")
            self.run_auto()
    
    def run_auto(self):
        if self.auto_mode:
            self.step_robot()
            self.root.after(50, self.run_auto)
    
    def reset_robot(self):
        self.auto_mode = False
        self.auto_button.config(text="Auto")
        self.robot_pos = [2, 2]
        self.path = [tuple(self.robot_pos)]
        self.draw_grid()
        self.sensors_text.delete(1.0, tk.END)
        self.info_label.config(text="Robot réinitialisé")
    
    def clear_path(self):
        self.path = [tuple(self.robot_pos)]
        self.draw_grid()
        self.info_label.config(text="Chemin effacé - Le robot continue")
    
    def run_robot(self):
        sensors = self.get_sensors()
        self.update_display(sensors, "En attente")


if __name__ == "__main__":
    root = tk.Tk()
    app = RobotWorld(root)
    
    messagebox.showinfo(
        "TP Agent Réactif",
        "Robot suiveur de murs - Obstacle exact de la fiche de TP\n\n"
        "Caractéristiques :\n"
        "- Robot = point noir\n"
        "- Mur = obstacle noir\n"
        "- 8 capteurs (N, NE, E, SE, S, SO, O, NO)\n"
        "- Règles appliquées du haut vers le bas\n\n"
        "Le robot suit le mur dans le sens horaire (mur à sa droite)\n"
        "Il ne s'arrête jamais et fait le tour de l'obstacle"
    )
    root.mainloop()