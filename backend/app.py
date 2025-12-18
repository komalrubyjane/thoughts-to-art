from flask import Flask, request, Response, jsonify
from flask_cors import CORS
from generate_art import generate_art
from io import BytesIO
import base64, queue, threading, time

app = Flask(__name__)
CORS(app)

@app.route("/generate")
def generate():
    thought = request.args.get("thought", "")
    quality = int(request.args.get("quality", 2))

    if not thought.strip():
        return jsonify({"error": "Empty prompt"}), 400

    q = queue.Queue()
    start_time = time.time()
    eta_buffer = []

    def progress_update(step, total_steps):
        elapsed = time.time() - start_time
        percent = int((step / total_steps) * 100)

        # ⛔ Ignore early unstable ETA
        if step < 4:
            q.put(f"data: progress:{percent}:calculating\n\n")
            return

        avg_step_time = elapsed / step
        remaining = avg_step_time * (total_steps - step)

        # ⛔ Clamp insane values
        remaining = min(remaining, 600)

        # ⛔ Smooth ETA
        eta_buffer.append(remaining)
        if len(eta_buffer) > 5:
            eta_buffer.pop(0)

        smooth_eta = sum(eta_buffer) / len(eta_buffer)

        q.put(f"data: progress:{percent}:{smooth_eta:.1f}\n\n")

    def run_generation():
        image = generate_art(thought, quality, progress_update)

        buf = BytesIO()
        image.save(buf, format="PNG")
        encoded = base64.b64encode(buf.getvalue()).decode()

        total_time = time.time() - start_time
        q.put(f"data: done:{encoded}:{total_time:.1f}\n\n")

    threading.Thread(target=run_generation).start()

    def stream():
        while True:
            msg = q.get()
            yield msg
            if msg.startswith("data: done"):
                break

    return Response(stream(), mimetype="text/event-stream")

if __name__ == "__main__":
    app.run(debug=True, threaded=True)
