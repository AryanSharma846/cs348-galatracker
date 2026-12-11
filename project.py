from flask import Flask, request, redirect
import sqlite3

website = Flask(__name__)


# ---------------------------------------------------------
# REQUIREMENT 2a - INSERT PARTICIPANT
# Main page allows a user to add a participant
# ---------------------------------------------------------

@website.route("/", methods=["GET", "POST"])
def home():

    database = sqlite3.connect("gala.db")


    # Requirement 2a - Insert data into Participant table
    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        donation = request.form["donation"]
        checked_in = request.form["checked_in"]
        ticket_type_id = request.form["ticket_type_id"]

        database.execute("""
            INSERT INTO Participant
            (name, email, donation, checked_in, ticket_type_id)
            VALUES (?, ?, ?, ?, ?)
        """, (name, email, donation, checked_in, ticket_type_id))

        database.commit()
        database.close()

        return redirect("/")


    # Requirement 2c - Get ticket types from database
    # Used to dynamically build the Ticket Type dropdown
    ticket_types = database.execute("""
        SELECT ticket_type_id, name
        FROM TicketType
    """).fetchall()


    # Get participant data to display on the main page
    participants = database.execute("""
        SELECT Participant.participant_id,
               Participant.name,
               Participant.email,
               Participant.donation,
               CASE
                   WHEN Participant.checked_in = 1 THEN 'Yes'
                   ELSE 'No'
               END,
               TicketType.name
        FROM Participant
        JOIN TicketType
        ON Participant.ticket_type_id = TicketType.ticket_type_id
    """).fetchall()


    database.close()


    # Requirement 2a - Form for inserting participants
    page = """
    <h1>Gala Participant Tracker</h1>

    <h2>Add Participant</h2>

    <form method="POST">

        Name:
        <input type="text" name="name">
        <br><br>

        Email:
        <input type="text" name="email">
        <br><br>

        Donation:
        <input type="number" name="donation">
        <br><br>

        Checked In:
        <select name="checked_in">
            <option value="0">No</option>
            <option value="1">Yes</option>
        </select>
        <br><br>

        Ticket Type:
        <select name="ticket_type_id">
    """


    # Requirement 2c - Dynamically create Ticket Type dropdown
    for ticket in ticket_types:

        page = page + "<option value='"
        page = page + str(ticket[0])
        page = page + "'>"
        page = page + ticket[1]
        page = page + "</option>"


    page = page + """
        </select>

        <br><br>

        <input type="submit" value="Add Participant">

    </form>


    <h2>Participants</h2>

    <table border="1">

        <tr>
            <th>Name</th>
            <th>Email</th>
            <th>Donation</th>
            <th>Checked In</th>
            <th>Ticket Type</th>
            <th>Edit</th>
            <th>Delete</th>
        </tr>
    """


    # Display all participants
    for participant in participants:

        page = page + "<tr>"

        page = page + "<td>" + participant[1] + "</td>"
        page = page + "<td>" + participant[2] + "</td>"
        page = page + "<td>$" + str(participant[3]) + "</td>"
        page = page + "<td>" + participant[4] + "</td>"
        page = page + "<td>" + participant[5] + "</td>"

        page = page + "<td>"
        page = page + "<a href='/edit/" + str(participant[0]) + "'>Edit</a>"
        page = page + "</td>"

        page = page + "<td>"
        page = page + "<a href='/delete/" + str(participant[0]) + "'>Delete</a>"
        page = page + "</td>"

        page = page + "</tr>"


    page = page + "</table>"

    page = page + "<br><br>"
    page = page + "<a href='/report'>View Participant Report</a>"

    return page



# ---------------------------------------------------------
# REQUIREMENT 2a - DELETE PARTICIPANT
# Deletes a participant from the Participant table
# ---------------------------------------------------------

@website.route("/delete/<participant_id>")
def delete(participant_id):

    database = sqlite3.connect("gala.db")

    database.execute("""
        DELETE FROM Participant
        WHERE participant_id = ?
    """, (participant_id,))

    database.commit()
    database.close()

    return redirect("/")



# ---------------------------------------------------------
# REQUIREMENT 2a - UPDATE PARTICIPANT
# Allows existing participant information to be edited
# ---------------------------------------------------------

@website.route("/edit/<participant_id>", methods=["GET", "POST"])
def edit(participant_id):

    database = sqlite3.connect("gala.db")


    # Requirement 2a - Update participant data
    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        donation = request.form["donation"]
        checked_in = request.form["checked_in"]
        ticket_type_id = request.form["ticket_type_id"]

        database.execute("""
            UPDATE Participant
            SET name = ?,
                email = ?,
                donation = ?,
                checked_in = ?,
                ticket_type_id = ?
            WHERE participant_id = ?
        """, (name, email, donation, checked_in,
              ticket_type_id, participant_id))

        database.commit()
        database.close()

        return redirect("/")


    # Get current participant information for edit form
    participant = database.execute("""
        SELECT name, email, donation,
               checked_in, ticket_type_id
        FROM Participant
        WHERE participant_id = ?
    """, (participant_id,)).fetchone()


    # Requirement 2c - Get Ticket Types from database
    ticket_types = database.execute("""
        SELECT ticket_type_id, name
        FROM TicketType
    """).fetchall()


    database.close()


    # Requirement 2a - Edit Participant form
    page = """
    <h1>Edit Participant</h1>

    <form method="POST">
    """

    page = page + "Name: "
    page = page + "<input type='text' name='name' value='" + participant[0] + "'>"
    page = page + "<br><br>"

    page = page + "Email: "
    page = page + "<input type='text' name='email' value='" + participant[1] + "'>"
    page = page + "<br><br>"

    page = page + "Donation: "
    page = page + "<input type='number' name='donation' value='" + str(participant[2]) + "'>"
    page = page + "<br><br>"


    page = page + "Checked In: "
    page = page + "<select name='checked_in'>"

    if participant[3] == 0:
        page = page + "<option value='0' selected>No</option>"
        page = page + "<option value='1'>Yes</option>"
    else:
        page = page + "<option value='0'>No</option>"
        page = page + "<option value='1' selected>Yes</option>"

    page = page + "</select>"
    page = page + "<br><br>"


    page = page + "Ticket Type: "
    page = page + "<select name='ticket_type_id'>"


    # Requirement 2c - Dynamically build Ticket Type dropdown
    for ticket in ticket_types:

        if ticket[0] == participant[4]:
            page = page + "<option value='" + str(ticket[0]) + "' selected>"
        else:
            page = page + "<option value='" + str(ticket[0]) + "'>"

        page = page + ticket[1]
        page = page + "</option>"

    page = page + "</select>"

    page = page + """
        <br><br>

        <input type="submit" value="Update Participant">

    </form>
    """

    return page



# ---------------------------------------------------------
# REQUIREMENT 2b - PARTICIPANT REPORT
# Filters participants by Ticket Type and donation range
# ---------------------------------------------------------

@website.route("/report", methods=["GET", "POST"])
def report():

    database = sqlite3.connect("gala.db")


    # Requirement 2c - Retrieve Ticket Types from database
    # Used to dynamically build report dropdown
    ticket_types = database.execute("""
        SELECT ticket_type_id, name
        FROM TicketType
    """).fetchall()


    # Requirement 2b - Report filter interface
    page = """
    <h1>Participant Report</h1>

    <form method="POST">

        Ticket Type:
        <select name="ticket_type_id">
    """


    # Requirement 2c - Dynamically build Ticket Type dropdown
    for ticket in ticket_types:

        page = page + "<option value='"
        page = page + str(ticket[0])
        page = page + "'>"
        page = page + ticket[1]
        page = page + "</option>"


    page = page + """
        </select>

        <br><br>

        Minimum Donation:
        <input type="number" name="minimum">

        <br><br>

        Maximum Donation:
        <input type="number" name="maximum">

        <br><br>

        <input type="submit" value="Generate Report">

    </form>
    """


    # Requirement 2b - Generate report using selected filters
    if request.method == "POST":

        ticket_type_id = request.form["ticket_type_id"]
        minimum = request.form["minimum"]
        maximum = request.form["maximum"]


        # Requirement 2b - Query used to filter report data
        participants = database.execute("""
            SELECT Participant.name,
                   Participant.email,
                   Participant.donation,
                   TicketType.name
            FROM Participant
            JOIN TicketType
            ON Participant.ticket_type_id = TicketType.ticket_type_id
            WHERE Participant.ticket_type_id = ?
            AND Participant.donation >= ?
            AND Participant.donation <= ?
        """, (ticket_type_id, minimum, maximum)).fetchall()


        page = page + """
        <h2>Results</h2>

        <table border="1">

            <tr>
                <th>Name</th>
                <th>Email</th>
                <th>Donation</th>
                <th>Ticket Type</th>
            </tr>
        """


        total_donation = 0


        # Requirement 2b - Display report results
        for participant in participants:

            page = page + "<tr>"
            page = page + "<td>" + participant[0] + "</td>"
            page = page + "<td>" + participant[1] + "</td>"
            page = page + "<td>$" + str(participant[2]) + "</td>"
            page = page + "<td>" + participant[3] + "</td>"
            page = page + "</tr>"

            total_donation = total_donation + participant[2]


        page = page + "</table>"


        # Requirement 2b - Report statistics
        page = page + "<p>Number of Participants: "
        page = page + str(len(participants))
        page = page + "</p>"


        if len(participants) > 0:

            average = total_donation / len(participants)

            page = page + "<p>Average Donation: $"
            page = page + str(round(average, 2))
            page = page + "</p>"


    database.close()


    page = page + """
    <br>
    <a href="/">Back to Participants</a>
    """

    return page


if __name__ == "__main__":
    website.run()