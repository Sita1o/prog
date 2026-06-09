import matplotlib.pyplot as plt
import networkx as nx
from collections import defaultdict, deque
import tkinter as tk
from tkinter import ttk, messagebox, filedialog


class Edge:
    def __init__(self, u, v, weight=1, delay=0):
        self.u = u
        self.v = v
        self.weight = weight
        self.delay = delay


class Vertex:
    def __init__(self, id):
        self.id = id
        self.time = 0

    # отримати всі вхідні дуги
    def get_incoming_edges(self, edges):
        return [e for e in edges if e.v == self.id]

    # перевірка чи існують вхідні дуги
    def has_incoming_edges(self, edges,cycle = False):
        if cycle:
            return any(e.v == self.id and e.u != self.id for e in edges)
        else:
            return len(self.get_incoming_edges(edges)) > 0

class Graph:
    def __init__(self):
        self.vertices = {}
        self.edges = []
        self.fictitious_start_added = False
        self.fictitious_end_added = False
        self.fictitious_root = None
        self.fictitious_root_end = None

    def add_vertex(self, id):
        if id not in self.vertices:
            self.vertices[id] = Vertex(id)

    def add_edge(self, u, v, weight):
        self.add_vertex(u)
        self.add_vertex(v)
        self.edges.append(Edge(u, v, weight, 0))

    def load_from_file(self, filename):
        with open(filename, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]

        edge_parts = lines[0].split()
        edges = []

        for part in edge_parts:
            u, v = part.split('-') 
            edges.append((u, v))

        weights = list(map(int, lines[1].split()))

        if len(edges) != len(weights):
            raise ValueError("Кількість дуг і ваг не співпадає!")
            

        for i, (u, v) in enumerate(edges):
            self.add_edge(u, v, weights[i])
    #розбиття графу на рівні для графічного відображення 
        # перевірка початкових вершин
    def add_fictitious_start(self):
        self.fictitious_start_added = False
        self.fictitious_root = None

        no_incoming = [
            v.id for v in self.vertices.values()
            if not v.has_incoming_edges(self.edges)
        ]

        if len(no_incoming) > 1:
            fictitious_root = "S"

            while fictitious_root in self.vertices:
                fictitious_root += "_"

            self.fictitious_root = fictitious_root
            self.fictitious_start_added = True

            self.add_vertex(fictitious_root)

            for v in no_incoming:
                self.add_edge(fictitious_root, v, 0)

            messagebox.showinfo(
                "Фіктивна вершина",
                f"Додано фіктивну початкову вершину {fictitious_root}"
            )

    # перевірка кінцевих вершин
    def add_fictitious_end(self):
        self.fictitious_end_added = False
        self.fictitious_root_end = None

        no_outgoing = []

        for v in self.vertices.values():
            has_outgoing = any(e.u == v.id for e in self.edges)

            if not has_outgoing:
                no_outgoing.append(v.id)

        if len(no_outgoing) > 1:
            fictitious_root_end = "T"

            while fictitious_root_end in self.vertices:
                fictitious_root_end += "_"

            self.fictitious_root_end = fictitious_root_end
            self.fictitious_end_added = True

            self.add_vertex(fictitious_root_end)

            for v in no_outgoing:
                self.add_edge(v, fictitious_root_end, 0)

            messagebox.showinfo(
                "Фіктивна вершина",
                f"Додано фіктивну кінцеву вершину {fictitious_root_end}"
            )
    def compute_levels(self):
        levels = []

        level_0 = [
            v.id for v in self.vertices.values()
            if not v.has_incoming_edges(self.edges, True)
        ]

        levels.append(level_0)

        visited = set(level_0)
        current_level = level_0

        while current_level:
            next_level = []

            for node in current_level:
                for e in self.edges:
                    if e.u == node and e.v not in visited:
                        next_level.append(e.v)
                        visited.add(e.v)

            if next_level:
                levels.append(next_level)

            current_level = next_level


        end_vertices = [
            v.id for v in self.vertices.values()
            if not any(e.u == v.id for e in self.edges)
        ]
        if len(end_vertices) == 1:
            end_vertex = end_vertices[0]
            for level in levels:
                if end_vertex in level:
                    level.remove(end_vertex)

            levels = [level for level in levels if level]
            levels.append([end_vertex])
        print(levels)
        return levels
    def compute_delays(self):
        for e in self.edges:
            t_i = self.vertices[e.u].time
            t_j = self.vertices[e.v].time

            e.delay = t_j - t_i - e.weight
    def draw(self, show_delay=False, critical_path=None):
        G = nx.DiGraph()

        for v in self.vertices.values():
            G.add_node(v.id)

        for e in self.edges:
            G.add_edge(e.u, e.v)

        levels = self.compute_levels()
        print(levels)
        pos = {}
        x_gap = 2
        y_gap = 2

        for i, level in enumerate(levels):
            for j, node in enumerate(level):
                pos[node] = (i * x_gap, -j * y_gap)
        for v in self.vertices:
            if v not in pos:
                pos[v] = (0, 0)
        # 🔹 вершини
        if show_delay:
            node_labels = {
                v.id: f"{v.time}"
                for v in self.vertices.values()
            }
        else:
            node_labels = {
                v.id: f"{v.id}"
                for v in self.vertices.values()
            }

        #  визначаємо критичні ребра
      
        critical_edges = set()
        if critical_path:
            for i in range(len(critical_path) - 1):
                critical_edges.add((critical_path[i], critical_path[i+1]))
        #  кольори ребер
        edge_colors = []
        for edge in G.edges():
            if edge in critical_edges:
                edge_colors.append("red")
            else:
                edge_colors.append("black")
    
        nx.draw(G, pos,
                with_labels=True,
                labels=node_labels,
                node_color='lightblue',
                node_size=750,
                edge_color=edge_colors,
                width=2)

        # підписи ребер
        if show_delay:
            edge_labels = {
                (e.u, e.v): f"{e.delay}"
                for e in self.edges
            }
        else:
            edge_labels = {
                (e.u, e.v): f"{e.weight}"
                for e in self.edges
            }
        
        nx.draw_networkx_edge_labels(
                G,
                pos,
                edge_labels=edge_labels,
                label_pos=0.3,
                rotate=False,
                bbox=dict(
                    boxstyle="round,pad=0.15",
                    fc="white",
                    ec="none",
                )
            )


        plt.show()
    def compute_event_times(self):

        remaining_vertices = set(self.vertices.keys())
        remaining_edges = self.edges.copy()

        while remaining_vertices:
            no_incoming = [
                v for v in remaining_vertices
                if not self.vertices[v].has_incoming_edges(remaining_edges)
            ]

            if not no_incoming:
                raise ValueError("Граф містить цикл!")

            for vi in no_incoming:
                t_i = self.vertices[vi].time

                for e in remaining_edges:
                    if e.u == vi:
                        vj = e.v
                        self.vertices[vj].time = max(
                            self.vertices[vj].time,
                            t_i + e.weight   # e_ij = weight
                        )

            remaining_vertices -= set(no_incoming)
            remaining_edges = [e for e in remaining_edges if e.u not in no_incoming]
    def find_critical_path(self):
        vertices = list(self.vertices.keys())
        n = len(vertices)

        index = {v: i for i, v in enumerate(vertices)}

        # матриці
        dist = [[float('-inf')] * n for _ in range(n)]
        path = [[[] for _ in range(n)] for _ in range(n)]

        # ініціалізація
        for v in vertices:
            i = index[v]
            dist[i][i] = 0
            path[i][i] = [v]

        # заповнення по дугах
        for e in self.edges:
            i = index[e.u]
            j = index[e.v]

            dist[i][j] = e.weight
            path[i][j] = [e.u, e.v]

      
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if dist[i][k] != float('-inf') and dist[k][j] != float('-inf'):
                        new_dist = dist[i][k] + dist[k][j]

                        if dist[i][j] < new_dist:
                            dist[i][j] = new_dist

                            path[i][j] = path[i][k] + path[k][j][1:]

        # шукаємо найдовший шлях
        max_length = float('-inf')
        best_path = []
        print(path)
        for i in range(n):
            for j in range(n):
                if dist[i][j] > max_length and len(path[i][j]) > 1:
                    max_length = dist[i][j]
                    best_path = path[i][j]
        # примусове додавання фіктивних вершин
        if self.fictitious_start_added:
            if best_path[0] != self.fictitious_root:
                best_path.insert(0, self.fictitious_root)

        if self.fictitious_end_added:
            if best_path[-1] != self.fictitious_root_end:
                best_path.append(self.fictitious_root_end)
        return best_path, max_length
    def edge_exists(self, u, v):
        return any(e.u == u and e.v == v for e in self.edges)





def open_create_graph():
    global current_graph
    current_graph = Graph()
    root.geometry("250x200") 
    # очищеня вікна
    for widget in root.winfo_children():
        widget.destroy()
    # поля вводу
    tk.Label(root, text="Дуга (i-j):").pack()
    edge_entry = tk.Entry(root)
    edge_entry.pack()

    tk.Label(root, text="Вага дуги:").pack()
    weight_entry = tk.Entry(root)
    weight_entry.pack()
   
    # 
    def add_edge_gui():
        edge_text = edge_entry.get()
        weight_text = weight_entry.get()

        try:
            u, v = edge_text.split('-')
            weight = int(weight_text)

            if current_graph.edge_exists(u, v):
                messagebox.showwarning("Помилка", "Дуга вже існує!")
                return

            current_graph.add_edge(u, v, weight)

            messagebox.showinfo("Ок", "Дугу додано")


            current_graph.draw()

        except:
            messagebox.showerror("Помилка", "Невірний формат! (A-B, вага число)")

    def save_to_file():
        if not current_graph.edges:
            messagebox.showwarning("Помилка", "Граф порожній!")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")]
        )

        if not file_path:
            return

        # формуємо рядки
        edges_line = " ".join([f"{e.u}-{e.v}" for e in current_graph.edges])
        weights_line = " ".join([str(e.weight) for e in current_graph.edges])

        with open(file_path, "w") as f:
            f.write(edges_line + "\n")
            f.write(weights_line + "\n")

        messagebox.showinfo("Ок", "Збережено!")
   
    def back_to_menu():
        global current_graph
        plt.close('all')
        current_graph = None
        root.geometry("200x100")
        create_main_menu()

    tk.Button(root, text="Додати дугу", command=add_edge_gui).pack(pady=5)
    tk.Button(root, text="Зберегти у файл", command=save_to_file).pack(pady=5)
    tk.Button(root, text="Назад", command=back_to_menu).pack(pady=5)
def load_and_run():
    file_path = filedialog.askopenfilename(
        title="Оберіть файл",
        filetypes=(("Text files", "*.txt"), ("All files", "*.*"))
    )

    if not file_path:
        return

    try:
        graph = Graph()
        graph.load_from_file(file_path)

        # 2) перевірка на необхідність фіктивних верщин 
        graph.add_fictitious_start()
        graph.add_fictitious_end()
        # 3) візуалізація початкового графу
        graph.draw()
        # 4) критичний шлях 
        path, length = graph.find_critical_path()
        print("\nКритичний шлях:")
        print(" -> ".join(path))
        print("Довжина:", length)
        # 5) перший алгоритм
        graph.compute_event_times()
        print("\nМоменти настання подій:")
        for v in graph.vertices.values():
            print(f"{v.id}: {v.time}")
        # 6) другий алгоритм
        graph.compute_delays()
        # 7) візуалізація графу з затримками та моментами настання подій
        print("\nГраф із затримками:")
        graph.draw(show_delay=True, critical_path=path)

    except Exception as e:
        messagebox.showerror("Помилка", str(e))
def create_main_menu():
    for widget in root.winfo_children():
        widget.destroy()

    tk.Button(root, text="Завантажити файл", command=load_and_run).pack(pady=10)
    tk.Button(root, text="Створити граф", command=open_create_graph).pack(pady=10)

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Графи / PERT")
    root.geometry("200x100")

    create_main_menu()

    root.mainloop()