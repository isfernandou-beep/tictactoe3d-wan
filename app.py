from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from game import Game3D

app = FastAPI()

game = Game3D()
clients = []  # [(ws, symbol)]

async def broadcast_state(message="OK"):
    for ws, _ in clients:
        await ws.send_json({
            "type": "state",
            "board": game.board,
            "turn": game.turn,
            "winner": game.winner,
            "message": message
        })

def reset_game():
    global game
    game = Game3D()

@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()

    if len(clients) >= 2:
        await ws.send_json({"type": "error", "message": "Sala llena (2 jugadores)."})
        await ws.close()
        return

    symbol = "X" if len(clients) == 0 else "O"
    clients.append((ws, symbol))

    await ws.send_json({"type": "welcome", "symbol": symbol})
    await broadcast_state("Jugador conectado")

    try:
        while True:
            data = await ws.receive_json()

            if data.get("type") == "move":
                if symbol != game.turn:
                    await ws.send_json({"type": "error", "message": "No es tu turno."})
                    continue

                ok, msg = game.play(data["x"], data["y"], data["z"])
                if not ok:
                    await ws.send_json({"type": "error", "message": msg})
                    continue

                await broadcast_state(msg)

    except WebSocketDisconnect:
        pass
    finally:
        # quitar desconectado
        for i, (cws, _) in enumerate(list(clients)):
            if cws == ws:
                clients.pop(i)
                break

        reset_game()
        if clients:
            await broadcast_state("Un jugador se desconectó. Partida reiniciada.")
