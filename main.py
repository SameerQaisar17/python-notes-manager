from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from database import create_table
from models import NoteManager


app = Flask(__name__)
app.secret_key = "change-this-to-a-random-secret-key"

manager = NoteManager()

create_table()


@app.route("/")
def index():
    search = request.args.get("search", "").strip()

    notes = manager.get_all_notes(search)

    return render_template(
        "index.html",
        notes=notes,
        search=search
    )


@app.route("/add", methods=["GET", "POST"])
def add_note():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        category = request.form.get("category", "").strip()

        if not title or not content:
            flash("Title and content are required.", "error")
            return render_template("add_note.html")

        if not category:
            category = "General"

        manager.add_note(title, content, category)

        flash("Note created successfully!", "success")
        return redirect(url_for("index"))

    return render_template("add_note.html")


@app.route("/edit/<int:note_id>", methods=["GET", "POST"])
def edit_note(note_id):
    note = manager.get_note(note_id)

    if note is None:
        flash("Note not found.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        category = request.form.get("category", "").strip()

        if not title or not content:
            flash("Title and content are required.", "error")
            return render_template("edit_note.html", note=note)

        if not category:
            category = "General"

        manager.update_note(
            note_id,
            title,
            content,
            category
        )

        flash("Note updated successfully!", "success")
        return redirect(url_for("index"))

    return render_template("edit_note.html", note=note)


@app.route("/delete/<int:note_id>", methods=["POST"])
def delete_note(note_id):
    deleted = manager.delete_note(note_id)

    if deleted:
        flash("Note deleted successfully!", "success")
    else:
        flash("Note not found.", "error")

    return redirect(url_for("index"))


@app.route("/pin/<int:note_id>", methods=["POST"])
def pin_note(note_id):
    updated = manager.toggle_pin(note_id)

    if updated:
        flash("Pin status updated.", "success")
    else:
        flash("Note not found.", "error")

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)