"""
AI Problem Reporter — Flask backend.
Converts informal problem descriptions into formal letters or official reports using AI.
"""
import os
from datetime import datetime, timezone, timedelta
from flask import Flask, request, jsonify, send_from_directory
from pathlib import Path

app = Flask(__name__, static_folder=None)

STATIC_DIR = Path(__file__).resolve().parent

# Indian Standard Time (UTC+5:30)
IST = timezone(timedelta(hours=5, minutes=30))


def _now_ist():
    """Current date and time in IST."""
    return datetime.now(IST)


def get_formal_text_with_ai(
    name: str, informal_problem: str, output_type: str, api_key: str | None
) -> str:
    """
    Use Gemini AI to convert informal problem into formal letter or report.
    Includes sender name and current date/time in IST.
    """
    now = _now_ist()
    date_str = now.strftime("%d %B %Y")
    time_str = now.strftime("%I:%M %p IST")

    if not api_key:
        return _fallback_formal_text(name, informal_problem, output_type, date_str, time_str)

    try:
        from google import genai

        client = genai.Client()

        type_instruction = (
            "Format it strictly as a formal letter: date and time (IST) at top, "
            "appropriate salutation (e.g. Dear Sir/Madam), subject line, formal body paragraphs, "
            "and proper sign-off (e.g. Yours faithfully) with the sender's name."
            if output_type == "letter"
            else "Format it strictly as an official report: title (e.g. OFFICIAL REPORT), "
            "reference/date/time in IST, submitted by, subject, sections (e.g. Introduction, "
            "Details of the Matter, Conclusion/Recommendation), and formal professional tone."
        )
        system_prompt = (
            "You are a professional writer. Turn the informal problem description into a polished, "
            "formal document. Use the exact name and date/time provided (show time as IST). "
            "Keep the meaning and facts unchanged; only improve tone, structure, and wording. "
            "Add appropriate formal phrases. Output only the final letter or report, no meta-commentary."
        )
        user_prompt = (
            f"Convert this into a {output_type}. Use IST for date and time.\n\n"
            f"Sender/Reporter name: {name}\n"
            f"Date to use: {date_str}\n"
            f"Time to use: {time_str} (IST)\n\n"
            f"{type_instruction}\n\n"
            f"Informal problem description:\n{informal_problem}"
        )

        prompt = f"{system_prompt}\n\n{user_prompt}"

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
        )

        text = getattr(response, "text", None)
        if isinstance(text, str) and text.strip():
            return text.strip()

        # Fallback extraction for SDK response shapes
        try:
            candidates = getattr(response, "candidates", []) or []
            for cand in candidates:
                content = getattr(cand, "content", None)
                parts = getattr(content, "parts", []) if content else []
                for part in parts:
                    t = getattr(part, "text", None)
                    if isinstance(t, str) and t.strip():
                        return t.strip()
        except Exception:
            pass

        raise RuntimeError("Gemini returned an empty response.")
    except Exception as e:
        raise RuntimeError(f"AI request failed: {e}") from e


def _fallback_formal_text(
    name: str, informal_problem: str, output_type: str, date_str: str, time_str: str
) -> str:
    """Fallback when OPENAI_API_KEY is not set: generate formal report or letter format."""
    if output_type == "report":
        return (
            f"OFFICIAL REPORT\n"
            f"{'=' * 40}\n\n"
            f"Date: {date_str}\n"
            f"Time: {time_str}\n"
            f"Submitted by: {name}\n\n"
            f"SUBJECT: Formal Report of the Matter\n\n"
            f"INTRODUCTION\n"
            f"The undersigned wishes to place on record the following matter for official "
            f"consideration and necessary action. This report is submitted in accordance with "
            f"the need to document the issue in a formal manner.\n\n"
            f"DETAILS OF THE MATTER\n"
            f"{informal_problem.strip()}\n\n"
            f"CONCLUSION\n"
            f"It is respectfully requested that the above matter be looked into at the earliest "
            f"convenience and appropriate steps be taken. I remain available for any further "
            f"information or clarification that may be required.\n\n"
            f"{'─' * 40}\n"
            f"Submitted by: {name}\n"
            f"Date: {date_str} | Time: {time_str} (IST)\n"
            f"End of Report"
        )
    # letter format
    return (
        f"Date: {date_str}\n"
        f"Time: {time_str} (IST)\n\n"
        f"To,\n"
        f"The Concerned Authority\n\n"
        f"Subject: Formal representation regarding the matter mentioned below\n\n"
        f"Dear Sir/Madam,\n\n"
        f"I am writing to bring to your kind notice the following matter and request that it "
        f"be considered for appropriate action at the earliest convenience.\n\n"
        f"The issue is as follows:\n\n"
        f"{informal_problem.strip()}\n\n"
        f"I request you to look into this matter and take the necessary steps. I shall be "
        f"grateful for your attention to this and remain available for any further details "
        f"or clarification as may be required.\n\n"
        f"Thanking you,\n\n"
        f"Yours faithfully,\n"
        f"{name}"
    )


@app.route("/api/formalize", methods=["POST"])
def formalize():
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    api_key = (data.get("apiKey") or "").strip()
    informal = (data.get("informalProblem") or "").strip()
    output_type = (data.get("outputType") or "letter").strip().lower()
    if output_type not in ("letter", "report"):
        output_type = "letter"

    if not name:
        return jsonify({"error": "Please enter your name."}), 400
    if not informal:
        return jsonify({"error": "Please enter your problem description."}), 400

    try:
        formal_text = get_formal_text_with_ai(name, informal, output_type, api_key)
        return jsonify({"formalText": formal_text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")


@app.route("/<path:path>")
def static_files(path):
    return send_from_directory(STATIC_DIR, path)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
