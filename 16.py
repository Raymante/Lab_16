import tkinter as tk
from tkinter import filedialog, messagebox
import os
import math

class OBJViewer:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("3D Viewer")
        self.window.geometry("1100x700")

        self.vertices = []
        self.faces = []
        self.materials = {}

        self.angle_x = 0
        self.angle_y = 0
        self.zoom = 1.0
        self.scale = 80
        self.center_x = 450
        self.center_y = 350

        self.create_interface()

        self.load_default_files()

        self.window.mainloop()

    def create_interface(self):

        top_frame = tk.Frame(self.window, bg="lightgray", height=50)
        top_frame.pack(side=tk.TOP, fill=tk.X)
        top_frame.pack_propagate(False)

        button_style = {'padx': 10, 'pady': 5, 'font': ('Arial', 10)}

        tk.Button(top_frame, text="Загрузить OBJ",
                  command=self.load_obj, bg="lightblue", **button_style).pack(side=tk.LEFT, padx=5)

        tk.Button(top_frame, text="Загрузить MTL",
                  command=self.load_mtl, bg="lightgreen", **button_style).pack(side=tk.LEFT, padx=5)

        tk.Button(top_frame, text="Сохранить вид",
                  command=self.save_view, bg="yellow", **button_style).pack(side=tk.LEFT, padx=5)

        tk.Button(top_frame, text="↻ Вращать +X",
                  command=lambda: self.rotate(30, 0), **button_style).pack(side=tk.LEFT, padx=5)

        tk.Button(top_frame, text="↺ Вращать -X",
                  command=lambda: self.rotate(-30, 0), **button_style).pack(side=tk.LEFT, padx=5)

        tk.Button(top_frame, text="↻ Вращать +Y",
                  command=lambda: self.rotate(0, 30), **button_style).pack(side=tk.LEFT, padx=5)

        tk.Button(top_frame, text="↺ Вращать -Y",
                  command=lambda: self.rotate(0, -30), **button_style).pack(side=tk.LEFT, padx=5)

        tk.Button(top_frame, text="+ Увеличить",
                  command=lambda: self.change_zoom(1.2), **button_style).pack(side=tk.LEFT, padx=5)

        tk.Button(top_frame, text="- Уменьшить",
                  command=lambda: self.change_zoom(0.8), **button_style).pack(side=tk.LEFT, padx=5)

        self.canvas = tk.Canvas(self.window, bg="white", width=900, height=600)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.canvas.bind("<B1-Motion>", self.mouse_rotate)
        self.canvas.bind("<MouseWheel>", self.mouse_zoom)

        info_frame = tk.Frame(self.window, bg="black", height=50)
        info_frame.pack(side=tk.BOTTOM, fill=tk.X)
        info_frame.pack_propagate(False)

        self.info_label = tk.Label(info_frame, text="Готов к работе",
                                   fg="white", bg="black", font=('Arial', 12))
        self.info_label.pack(pady=15)

        self.material_label = tk.Label(info_frame, text="Материалы: не загружены",
                                       fg="lightblue", bg="black", font=('Arial', 10))
        self.material_label.pack()

    def load_default_files(self):
        try:
            if os.path.exists("model.mtl"):
                self.parse_mtl("model.mtl")
                self.material_label.config(text="Материалы: загружены из model.mtl")

            if os.path.exists("icosahedron.obj"):
                self.parse_obj("icosahedron.obj")
                self.info_label.config(text="Икосаэдр загружен - 12 вершин, 20 граней")
                self.draw()
        except:
            pass

    def load_obj(self):
        filename = filedialog.askopenfilename(
            title="Выберите OBJ файл",
            filetypes=[("OBJ files", "*.obj"), ("Все файлы", "*.*")]
        )

        if filename:
            try:
                self.parse_obj(filename)
                name = os.path.basename(filename)
                self.info_label.config(text=f"Загружен: {name} - {len(self.vertices)} вершин, {len(self.faces)} граней")
                self.draw()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить файл:\n{str(e)}")

    def load_mtl(self):
        filename = filedialog.askopenfilename(
            title="Выберите MTL файл",
            filetypes=[("MTL files", "*.mtl"), ("Все файлы", "*.*")]
        )

        if filename:
            try:
                self.parse_mtl(filename)
                name = os.path.basename(filename)
                self.material_label.config(text=f"Материалы: {len(self.materials)} из {name}")
                self.draw()
            except:
                messagebox.showerror("Ошибка", "Ошибка загрузки MTL файла")

    def parse_mtl(self, filename):
        self.materials = {}
        current_mtl = None

        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()

                if not line or line.startswith('#'):
                    continue

                parts = line.split()

                if parts[0] == 'newmtl':
                    current_mtl = parts[1]
                    self.materials[current_mtl] = [0.8, 0.8, 0.8]

                elif parts[0] == 'Kd' and current_mtl:
                    try:
                        r = float(parts[1])
                        g = float(parts[2])
                        b = float(parts[3])
                        self.materials[current_mtl] = [r, g, b]
                    except:
                        pass

    def parse_obj(self, filename):
        self.vertices = []
        self.faces = []
        current_material = None

        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()

                if not line or line.startswith('#'):
                    continue

                parts = line.split()

                if len(parts) < 2:
                    continue

                if parts[0] == 'v':
                    try:
                        x = float(parts[1])
                        y = float(parts[2])
                        z = float(parts[3]) if len(parts) > 3 else 0.0
                        self.vertices.append([x, y, z])
                    except:
                        continue

                elif parts[0] == 'f':
                    try:
                        face_verts = []
                        for part in parts[1:]:
                            idx = int(part.split('/')[0]) - 1
                            if 0 <= idx < len(self.vertices):
                                face_verts.append(idx)

                        if len(face_verts) >= 3:
                            self.faces.append({
                                'verts': face_verts,
                                'material': current_material
                            })
                    except:
                        continue

                elif parts[0] == 'usemtl':
                    current_material = parts[1]

                elif parts[0] == 'mtllib':
                    mtl_file = parts[1]
                    mtl_path = os.path.join(os.path.dirname(filename), mtl_file)
                    if os.path.exists(mtl_path):
                        self.parse_mtl(mtl_path)
                        self.material_label.config(text=f"Материалы: автозагрузка из {mtl_file}")

    def project_point(self, vertex):
        x, y, z = vertex

        rx = math.radians(self.angle_x)
        ry = math.radians(self.angle_y)

        x1 = x * math.cos(ry) - z * math.sin(ry)
        z1 = x * math.sin(ry) + z * math.cos(ry)

        y1 = y * math.cos(rx) - z1 * math.sin(rx)

        scale = self.scale * self.zoom
        screen_x = self.center_x + x1 * scale
        screen_y = self.center_y - y1 * scale

        return screen_x, screen_y

    def draw(self):
        self.canvas.delete("all")

        if not self.vertices or not self.faces:
            self.canvas.create_text(450, 300, text="Загрузите OBJ файл",
                                    font=('Arial', 16), fill="blue")
            return

        material_count = {}

        for face in self.faces:
            material_name = face['material']

            if material_name and material_name in self.materials:
                r, g, b = self.materials[material_name]
                color = f'#{int(r * 255):02x}{int(g * 255):02x}{int(b * 255):02x}'

                if material_name in material_count:
                    material_count[material_name] += 1
                else:
                    material_count[material_name] = 1
            else:
                color = '#808080'

            points = []
            for idx in face['verts']:
                if idx < len(self.vertices):
                    x, y = self.project_point(self.vertices[idx])
                    points.extend([x, y])

            if len(points) >= 6:
                self.canvas.create_polygon(points, fill=color, outline='black', width=1)

        info_y = 20

        info_text = f"Икосаэдр | Вершин: {len(self.vertices)} | Граней: {len(self.faces)} | "
        info_text += f"Вращение: X={self.angle_x}°, Y={self.angle_y}° | Масштаб: {self.zoom:.1f}x"
        self.canvas.create_text(10, info_y, text=info_text, anchor=tk.NW,
                                fill='blue', font=('Arial', 10))

        if material_count:
            materials_info = "Материалы: "
            for mat, count in material_count.items():
                materials_info += f"{mat}({count}) "
            self.canvas.create_text(10, info_y + 20, text=materials_info, anchor=tk.NW,
                                    fill='green', font=('Arial', 10))

        self.canvas.create_text(10, 580, text="Управление: ЛКМ - вращение, Колёсико - масштаб",
                                anchor=tk.NW, fill='gray', font=('Arial', 9))

    def rotate(self, dx, dy):
        self.angle_x += dx
        self.angle_y += dy
        self.draw()

    def change_zoom(self, factor):
        self.zoom *= factor
        self.zoom = max(0.2, min(3.0, self.zoom))
        self.draw()

    def mouse_rotate(self, event):
        if hasattr(self, 'last_x'):
            dx = event.x - self.last_x
            dy = event.y - self.last_y
            self.angle_y += dx * 0.5
            self.angle_x += dy * 0.5
            self.draw()

        self.last_x = event.x
        self.last_y = event.y

    def mouse_zoom(self, event):
        if event.delta > 0:
            self.zoom *= 1.1
        else:
            self.zoom /= 1.1
        self.zoom = max(0.2, min(3.0, self.zoom))
        self.draw()

    def save_view(self):
        filename = filedialog.asksaveasfilename(
            title="Сохранить изображение",
            defaultextension=".ps",
            filetypes=[
                ("PostScript", "*.ps"),
                ("Все файлы", "*.*")
            ]
        )

        if filename:
            try:
                self.canvas.postscript(file=filename, colormode='color')
                messagebox.showinfo("Успех", f"Изображение сохранено:\n{filename}")
            except:
                messagebox.showerror("Ошибка", "Не удалось сохранить файл")


if __name__ == "__main__":
    app = OBJViewer()