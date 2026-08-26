from flask import Flask, jsonify, request, send_from_directory

from app.agent import Agent


app = Flask(
    __name__,
    static_folder="frontend",
    static_url_path="",
)

agent = Agent()


@app.get("/")
def index():
    return send_from_directory(
        app.static_folder,
        "index.html",
    )


@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify(
            {
                "error": "Invalid request body.",
            }
        ), 400

    message = data.get("message")

    if not isinstance(message, str) or not message.strip():
        return jsonify(
            {
                "error": "Message is required.",
            }
        ), 400

    try:
        response = agent.ask(message.strip())

        return jsonify(
            {
                "response": response,
            }
        )

    except Exception:
        app.logger.exception("Error while processing chat request.")

        return jsonify(
            {
                "error": (
                    "Something went wrong while processing "
                    "your message."
                )
            }
        ), 500


@app.post("/api/reset")
def reset():
    try:
        agent.reset_history()

        return jsonify(
            {
                "success": True,
            }
        )

    except Exception:
        app.logger.exception("Error while resetting conversation.")

        return jsonify(
            {
                "error": "Unable to reset the conversation.",
            }
        ), 500


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
    )