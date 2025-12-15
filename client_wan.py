import json
import threading
import tkinter as tk
import websocket  # pip install websocket-client

SIZE = 4

class ClientWAN:
    def __init__(self, root):
        self.root = root
        self.root.title("Cliente Tic Tac Toe 3D (WAN)")

        self.ws = None
        self.symbol = None

        self.board = [[[None for _ in range(SIZE)] for _ in range(SIZE)] for _ in range(SIZE)]
        self.turn = "X"
        self.winner = None

        top = tk.Frame(root)
        top.pack(pady=6)

        tk.Label(top, text="WebSocket URL:").pack(side="left")
        self.url_entry = tk.Entry(top, width=55)
        self.url_entry.insert(0, "ws://127.0.0.1:8000/ws")  # LOCAL
        self.url_entry.pack(side="left", padx=6)

        tk.Button(top, text="Conectar", command=self.connect).pack(side="left")

        self.status = tk.Label(root, text="Desconectado", font=("Segoe UI", 12))
        self.status.pack(pady=6)

        layer = tk.Frame(root)
        layer.pack()

        self.layer_var = tk.IntVar(value=0)
        tk.Label(layer, text="Capa Z:").pack(side="left")
        tk.Spinbox(layer, from_=0, to=SIZE-1, textvariable=self.layer_var, width=5,
                   command=self.render_layer).pack(side="left", padx=6)

        self.grid_frame = tk.Frame(root)
        self.grid_frame.pack(pady=10)

        self.buttons = [[None for _ in range(SIZE)] for _ in range(SIZE)]
        for y in range(SIZE):
            for x in range(SIZE):
                b = tk.Button(
                    self.grid_frame, text=" ", width=6, height=3,
                    command=lambda x=x, y=y: self.on_click(x, y)
                )
                b.grid(row=y, column=x, padx=3, pady=3)
                self.buttons[y][x] = b

        self.render_layer()

    def connect(self):
        if self.ws is not None:
            return

        url = self.url_entry.get().strip()
        self.status.config(text="Conectando... (si Render estaba dormido puede tardar)")

        try:
            self.ws = websocket.WebSocket()
            self.ws.connect(url)
            threading.Thread(target=self.recv_loop, daemon=True).start()
        except Exception as e:
            self.status.config(text=f"Error conectando: {e}")
            self.ws = None

    def recv_loop(self):
        try:
            while True:
                raw = self.ws.recv()
                if not raw:
                    break
                msg = json.loads(raw)
                self.root.after(0, self.handle_msg, msg)
        except Exception:
            pass
        finally:
            self.root.after(0, self.on_disconnect)

    def handle_msg(self, msg):
        t = msg.get("type")

        if t == "welcome":
            self.symbol = msg.get("symbol")
            self.status.config(text=f"Conectado. Tú eres: {self.symbol}")

        elif t == "state":
            self.board = msg.get("board", self.board)
            self.turn = msg.get("turn", self.turn)
            self.winner = msg.get("winner", self.winner)
            info = msg.get("message", "")

            if self.winner:
                self.status.config(text=f"Resultado: {self.winner} | {info}")
            else:
                self.status.config(text=f"Tú: {self.symbol} | Turno: {self.turn} | {info}")

            self.render_layer()

        elif t == "error":
            self.status.config(text=f"Error: {msg.get('message', 'desconocido')}")

    def on_disconnect(self):
        self.status.config(text="Desconectado.")
        self.ws = None
        self.symbol = None

    def render_layer(self):
        z = int(self.layer_var.get())
        for y in range(SIZE):
            for x in range(SIZE):
                v = self.board[x][y][z]
                self.buttons[y][x].config(text=v if v else " ")

    def on_click(self, x, y):
        if self.ws is None or self.symbol is None:
            self.status.config(text="Conéctate primero.")
            return

        z = int(self.layer_var.get())
        try:
            self.ws.send(json.dumps({"type": "move", "x": x, "y": y, "z": z}))
        except Exception as e:
            self.status.config(text=f"Error enviando: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    ClientWAN(root)
    root.mainloop()
