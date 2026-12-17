
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from database import (
    initialize_database,
    get_drafts,
    get_draft,
    save_decision,
    mark_as_sent,
    get_decision_history
)


app = Flask(__name__)

app.secret_key = "local-approval-demo-secret"


# Home page: Display all pending email drafts
@app.route("/")
def index():

    drafts = get_drafts()

    return render_template(
        "index.html",
        drafts=drafts
    )


# Approve an email without editing
@app.route("/approve/<int:draft_id>", methods=["POST"])
def approve(draft_id):

    reviewer = request.form.get("reviewer", "").strip()

    try:

        save_decision(
            draft_id=draft_id,
            reviewer=reviewer,
            decision="APPROVED",
            reason="Approved without changes."
        )

        flash("Email approved successfully!", "success")

    except ValueError as error:

        flash(str(error), "error")

    return redirect(url_for("index"))


# Edit an email and approve it
@app.route("/edit/<int:draft_id>", methods=["GET", "POST"])
def edit(draft_id):

    draft = get_draft(draft_id)

    if draft is None:
        flash("Email draft not found.", "error")
        return redirect(url_for("index"))

    if draft["status"] != "DRAFT":
        flash("Only DRAFT emails can be edited.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":

        reviewer = request.form.get("reviewer", "").strip()
        subject = request.form.get("subject", "").strip()
        body = request.form.get("body", "").strip()
        reason = request.form.get("reason", "").strip()

        try:

            save_decision(
                draft_id=draft_id,
                reviewer=reviewer,
                decision="EDIT_AND_APPROVE",
                reason=reason,
                subject=subject,
                body=body
            )

            flash(
                "Email edited and approved successfully!",
                "success"
            )

            return redirect(url_for("index"))

        except ValueError as error:

            flash(str(error), "error")

    return render_template(
        "edit.html",
        draft=draft
    )


# Reject an email with a reason
@app.route("/reject/<int:draft_id>", methods=["POST"])
def reject(draft_id):

    reviewer = request.form.get("reviewer", "").strip()

    reason = request.form.get("reason", "").strip()

    try:

        save_decision(
            draft_id=draft_id,
            reviewer=reviewer,
            decision="REJECTED",
            reason=reason
        )

        flash("Email rejected successfully!", "success")

    except ValueError as error:

        flash(str(error), "error")

    return redirect(url_for("index"))


# Display approval and rejection history
@app.route("/history")
def history():

    decisions = get_decision_history()

    return render_template(
        "history.html",
        decisions=decisions
    )


# Mark an approved email as sent
@app.route("/mark-sent/<int:draft_id>", methods=["POST"])
def mark_sent(draft_id):

    try:

        mark_as_sent(draft_id)

        flash("Email status changed to SENT.", "success")

    except ValueError as error:

        flash(str(error), "error")

    return redirect(url_for("index"))


# Start Flask application
if __name__ == "__main__":

    initialize_database()

    print("Email Approval Dashboard is starting...")

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
