# backend/app.py
from flask import Flask, request, jsonify
from transformers import pipeline, set_seed
import os
from hinting import to_hint_mode

app = Flask(__name__)

# Config
MODEL_NAME = os.environ.get("MODEL_NAME", "distilgpt2")  # small model; change if you have better local model
SEED = 42

# Load generator pipeline (text-generation)
print("Loading model:", MODEL_NAME)
generator = pipeline("text-generation", model=MODEL_NAME, device=-1)  # device=-1 => CPU
set_seed(SEED)
print("Model loaded.")

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json or {}
    message = data.get("message", "").strip()
    mode = data.get("mode", "hint")  # default is hint mode
    if not message:
        return jsonify({"error": "No message provided."}), 400

    # Add a clear prompt to make the model produce an "explanatory" answer.
    system_prompt = ("You are Enthiran, a helpful study assistant for students. "
                     "Provide explanations, hints, and step-by-step guidance. "
                     "When the user asks for code, give hints or pseudocode rather than full copyable solutions unless explicitly allowed.")
    prompt = f"{system_prompt}\n\nStudent: {message}\n\nEnthiran:"
    # Generate (short)
    try:
        gen = generator(prompt, max_length=200, num_return_sequences=1, do_sample=True, top_p=0.95, temperature=0.7)
        raw = gen[0]['generated_text']
        # Remove prompt prefix from raw
        if "Enthiran:" in raw:
            answer = raw.split("Enthiran:", 1)[1].strip()
        else:
            answer = raw.strip()
    except Exception as e:
        return jsonify({"error": f"Generation error: {str(e)}"}), 500

    # Transform to hint-mode if requested
    if mode == "hint":
        safe_answer = to_hint_mode(answer)
    else:
        # If user asked for 'full' (dangerous), we still enforce partial safety here:
        safe_answer = to_hint_mode(answer)

    return jsonify({
        "answer": safe_answer,
        "raw": answer  # raw kept for debugging — you can remove in production
    })

if __name__ == "__main__":
    # Use port env if provided
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
