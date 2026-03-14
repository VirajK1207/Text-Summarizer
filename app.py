# app.py - Flask Backend
# Main server that handles all routes and API endpoints

from flask import Flask, render_template, request, jsonify
from summarizer import summarize_text
from scraper import scrape_url

# Initialize Flask app
app = Flask(__name__)


# Route 1 - Homepage
# Serves the main HTML page when user opens the app
@app.route("/")
def index():
    return render_template("index.html")


# Route 2 - Summarize Text
# Receives text directly from the user and returns summary
@app.route("/summarize", methods=["POST"])
def summarize():
    try:
        data   = request.get_json()
        text   = data.get("text", "").strip()
        length = data.get("length", "medium")

        if not text:
            return jsonify({
                "success": False,
                "error": "Please enter some text to summarize."
            }), 400

        if len(text.split()) < 50:
            return jsonify({
                "success": False,
                "error": "Text is too short. Please enter at least 50 words."
            }), 400

        result = summarize_text(text, length)
        return jsonify(result)

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Something went wrong: {str(e)}"
        }), 500


# Route 3 - Summarize from URL
# Scrapes the URL first, then summarizes the extracted text
@app.route("/summarize-url", methods=["POST"])
def summarize_from_url():
    try:
        data   = request.get_json()
        url    = data.get("url", "").strip()
        length = data.get("length", "medium")

        if not url:
            return jsonify({
                "success": False,
                "error": "Please enter a URL."
            }), 400

        # Step 1 - Scrape the URL
        scraped = scrape_url(url)

        if not scraped["success"]:
            return jsonify(scraped), 400

        # Step 2 - Summarize the scraped text
        result = summarize_text(scraped["text"], length)

        # Step 3 - Add title to response
        if result["success"]:
            result["title"] = scraped.get("title", "")

        return jsonify(result)

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Something went wrong: {str(e)}"
        }), 500


# Run the app
if __name__ == "__main__":
    app.run(debug=True)