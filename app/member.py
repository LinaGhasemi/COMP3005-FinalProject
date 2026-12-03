import psycopg2
from datetime import date
from decimal import Decimal, InvalidOperation


def register_member(connection):
    print("\n===== User Registration =====")

    first_name = input("First name: ").strip()
    last_name = input("Last name: ").strip()
    email = input("Email: ").strip().lower()
    date_of_birth = input("Date of birth (YYYY-MM-DD): ").strip()
    gender = input("Gender: ").strip()
    phone = input("Phone number: ").strip()
    address = input("Home address: ").strip()

    if not first_name or not last_name or not email:
        print("First name, last name and email are required.")
        return

    if "@" not in email:
        print("Invalid email address.")
        return

    try:
        if date_of_birth:
            date_of_birth = date.fromisoformat(date_of_birth)
        else:
            date_of_birth = None

    except ValueError:
        print("Invalid date. Use YYYY-MM-DD.")
        return

    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO Member
                    (first_name, last_name, email,
                     date_of_birth, gender, phone, address)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING member_id
                """, (
                    first_name,
                    last_name,
                    email,
                    date_of_birth,
                    gender or None,
                    phone or None,
                    address or None
                ))

                member_id = cursor.fetchone()[0]

        print("Member registered successfully!")
        print("Your Member ID is:", member_id)

    except psycopg2.errors.UniqueViolation:
        print("Registration failed: Email or member ID already exists.")

    except psycopg2.Error as error:
        print("Registration failed:", error)


def view_profile(connection, member_id):
    with connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT first_name, last_name, email,
                       date_of_birth, gender, phone, address
                FROM Member
                WHERE member_id = %s
            """, (member_id,))

            member = cursor.fetchone()

    if member is None:
        print("Member not found.")
        return

    print("\n===== Personal Information =====")
    print("Member ID:", member_id)
    print("First Name:", member[0])
    print("Last Name:", member[1])
    print("Email:", member[2])
    print("Date of Birth:", member[3])
    print("Gender:", member[4])
    print("Phone:", member[5])
    print("Address:", member[6])


def profile_management(connection):
    print("\n===== Profile Management =====")

    try:
        member_id = int(input("Enter your Member ID: "))
    except ValueError:
        print("Invalid Member ID.")
        return

    with connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT first_name, last_name
                FROM Member
                WHERE member_id = %s
            """, (member_id,))

            member = cursor.fetchone()

    if member is None:
        print("Member not found.")
        return

    print(f"Welcome, {member[0]} {member[1]}!")

    while True:
        print("\n===== Profile Management =====")
        print("1. View Personal Information")
        print("2. Update Personal Information")
        print("3. View Fitness Goals")
        print("4. Add Fitness Goal")
        print("5. Update Fitness Goal")
        print("6. Return to Member Menu")

        choice = input("Enter your choice: ")

        if choice == "1":
            view_profile(connection, member_id)

        elif choice == "2":
            update_profile(connection, member_id)

        elif choice == "3":
            view_fitness_goals(connection, member_id)

        elif choice == "4":
            add_fitness_goal(connection, member_id)

        elif choice == "5":
            update_fitness_goal(connection, member_id)

        elif choice == "6":
            break

        else:
            print("Invalid choice. Please try again.")


def update_profile(connection, member_id):
    print("\n===== Update Personal Information =====")
    print("Leave a field blank to keep its current value.")

    first_name = input("New first name: ").strip()
    last_name = input("New last name: ").strip()
    email = input("New email: ").strip().lower()
    date_of_birth = input("New date of birth (YYYY-MM-DD): ").strip()
    gender = input("New gender: ").strip()
    phone = input("New phone number: ").strip()
    address = input("New address: ").strip()

    if email and "@" not in email:
        print("Invalid email address.")
        return

    try:
        date_of_birth = (
            date.fromisoformat(date_of_birth)
            if date_of_birth else None
        )

    except ValueError:
        print("Invalid date. Use YYYY-MM-DD.")
        return

    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    UPDATE Member
                    SET first_name = COALESCE(%s, first_name),
                        last_name = COALESCE(%s, last_name),
                        email = COALESCE(%s, email),
                        date_of_birth = COALESCE(%s, date_of_birth),
                        gender = COALESCE(%s, gender),
                        phone = COALESCE(%s, phone),
                        address = COALESCE(%s, address)
                    WHERE member_id = %s
                """, (
                    first_name or None,
                    last_name or None,
                    email or None,
                    date_of_birth,
                    gender or None,
                    phone or None,
                    address or None,
                    member_id
                ))

        print("Personal information updated successfully!")

    except psycopg2.errors.UniqueViolation:
        print("Update failed: Email already exists.")

    except psycopg2.Error as error:
        print("Update failed:", error)


def view_fitness_goals(connection, member_id):
    with connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT goal_id, goal_type, target_value,
                       start_date, target_date, status
                FROM FitnessGoal
                WHERE member_id = %s
                ORDER BY goal_id
            """, (member_id,))

            goals = cursor.fetchall()

    print("\n===== Fitness Goals =====")

    if not goals:
        print("No fitness goals found.")
        return

    for goal in goals:
        print("Goal ID:", goal[0])
        print("Goal Type:", goal[1])
        print("Target Value:", goal[2])
        print("Start Date:", goal[3])
        print("Target Date:", goal[4])
        print("Status:", goal[5])


def add_fitness_goal(connection, member_id):
    print("\n===== Add Fitness Goal =====")

    goal_type = input("Goal type: ").strip()

    if not goal_type:
        print("Goal type is required.")
        return

    try:
        target_value = Decimal(input("Target value: "))

        if not target_value.is_finite() or target_value <= 0:
            print("Target value must be positive.")
            return

        start_date = date.fromisoformat(
            input("Start date (YYYY-MM-DD): ")
        )

        target_date_input = input(
            "Target date (YYYY-MM-DD, optional): "
        ).strip()

        target_date = (
            date.fromisoformat(target_date_input)
            if target_date_input else None
        )

    except (ValueError, InvalidOperation):
        print("Invalid number or date.")
        return

    if target_date and target_date < start_date:
        print("Target date cannot be before start date.")
        return

    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO FitnessGoal
                    (member_id, goal_type, target_value,
                     start_date, target_date)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING goal_id
                """, (
                    member_id,
                    goal_type,
                    target_value,
                    start_date,
                    target_date
                ))

                goal_id = cursor.fetchone()[0]

        print("Fitness goal added successfully!")
        print("Goal ID:", goal_id)

    except psycopg2.Error as error:
        print("Failed to add fitness goal:", error)


def update_fitness_goal(connection, member_id):
    view_fitness_goals(connection, member_id)

    print("\n===== Update Fitness Goal =====")

    try:
        goal_id = int(input("Enter Goal ID: "))

        value_input = input(
            "New target value (optional): "
        ).strip()

        target_value = (
            Decimal(value_input) if value_input else None
        )

        if target_value is not None:
            if not target_value.is_finite() or target_value <= 0:
                print("Target value must be positive.")
                return

        date_input = input(
            "New target date (YYYY-MM-DD, optional): "
        ).strip()

        target_date = (
            date.fromisoformat(date_input)
            if date_input else None
        )

    except (ValueError, InvalidOperation):
        print("Invalid ID, number or date.")
        return

    status = input(
        "New status (Active/Completed/Cancelled, optional): "
    ).strip().capitalize()

    if status and status not in (
        "Active", "Completed", "Cancelled"
    ):
        print("Invalid goal status.")
        return

    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    UPDATE FitnessGoal
                    SET target_value = COALESCE(%s, target_value),
                        target_date = COALESCE(%s, target_date),
                        status = COALESCE(%s, status)
                    WHERE goal_id = %s
                      AND member_id = %s
                """, (
                    target_value,
                    target_date,
                    status or None,
                    goal_id,
                    member_id
                ))

                updated = cursor.rowcount

        if updated == 0:
            print("Fitness goal not found for this member.")
        else:
            print("Fitness goal updated successfully!")

    except psycopg2.Error as error:
        print("Failed to update fitness goal:", error)


def view_health_history(connection, member_id):
    with connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT metric_id, height, weight,
                       heart_rate, recorded_at
                FROM HealthMetric
                WHERE member_id = %s
                ORDER BY recorded_at DESC, metric_id DESC
            """, (member_id,))

            metrics = cursor.fetchall()

    print("\n===== Health Metric History =====")

    if not metrics:
        print("No health metrics found.")
        return

    for metric in metrics:
        print("Metric ID:", metric[0])
        print("Height (cm):", metric[1])
        print("Weight (kg):", metric[2])
        print("Heart Rate (bpm):", metric[3])
        print("Recorded At:", metric[4])


def add_health_metrics(connection, member_id):
    print("\n===== Add Health Metrics =====")
    print("Leave unavailable measurements blank.")

    try:
        height_input = input("Height (cm): ").strip()
        weight_input = input("Weight (kg): ").strip()
        heart_rate_input = input("Heart rate (bpm): ").strip()

        height = (
            Decimal(height_input) if height_input else None
        )

        weight = (
            Decimal(weight_input) if weight_input else None
        )

        heart_rate = (
            int(heart_rate_input) if heart_rate_input else None
        )

    except (ValueError, InvalidOperation):
        print("Invalid measurement. Enter numeric values.")
        return

    if height is None and weight is None and heart_rate is None:
        print("At least one measurement is required.")
        return

    if height is not None:
        if not height.is_finite() or height <= 0:
            print("Height must be positive.")
            return

    if weight is not None:
        if not weight.is_finite() or weight <= 0:
            print("Weight must be positive.")
            return

    if heart_rate is not None and heart_rate <= 0:
        print("Heart rate must be positive.")
        return

    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO HealthMetric
                    (member_id, height, weight, heart_rate)
                    VALUES (%s, %s, %s, %s)
                    RETURNING metric_id, recorded_at
                """, (
                    member_id,
                    height,
                    weight,
                    heart_rate
                ))

                metric = cursor.fetchone()

        print("Health metrics recorded successfully!")
        print("Metric ID:", metric[0])
        print("Recorded At:", metric[1])

    except psycopg2.Error as error:
        print("Failed to record health metrics:", error)


def health_history(connection):
    print("\n===== Health History =====")

    try:
        member_id = int(input("Enter your Member ID: "))

    except ValueError:
        print("Invalid Member ID.")
        return

    with connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT first_name, last_name
                FROM Member
                WHERE member_id = %s
            """, (member_id,))

            member = cursor.fetchone()

    if member is None:
        print("Member not found.")
        return

    print(f"Welcome, {member[0]} {member[1]}!")

    while True:
        print("\n===== Health History =====")
        print("1. View Health History")
        print("2. Add Health Metrics")
        print("3. Return to Member Menu")

        choice = input("Enter your choice: ")

        if choice == "1":
            view_health_history(connection, member_id)

        elif choice == "2":
            add_health_metrics(connection, member_id)

        elif choice == "3":
            break

        else:
            print("Invalid choice. Please try again.")


def member_dashboard(connection):
    print("\n===== Member Dashboard =====")

    try:
        member_id = int(input("Enter your Member ID: "))

    except ValueError:
        print("Invalid Member ID.")
        return

    try:
        with connection:
            with connection.cursor() as cursor:

                # Retrieve dashboard information using the view
                cursor.execute("""
                    SELECT member_id, first_name, last_name,
                           height, weight, heart_rate,
                           recorded_at, active_goals,
                           classes_attended
                    FROM MemberDashboardView
                    WHERE member_id = %s
                """, (member_id,))

                dashboard = cursor.fetchone()

                if dashboard is None:
                    print("Member not found.")
                    return

                # Retrieve active fitness goals
                cursor.execute("""
                    SELECT goal_id, goal_type, target_value,
                           start_date, target_date
                    FROM FitnessGoal
                    WHERE member_id = %s
                      AND status = 'Active'
                    ORDER BY goal_id
                """, (member_id,))

                goals = cursor.fetchall()

                # Retrieve upcoming personal training sessions
                cursor.execute("""
                    SELECT pts.session_id,
                           t.first_name, t.last_name,
                           r.room_name,
                           pts.start_time, pts.end_time
                    FROM PersonalTrainingSession pts
                    JOIN Trainer t
                        ON pts.trainer_id = t.trainer_id
                    JOIN Room r
                        ON pts.room_id = r.room_id
                    WHERE pts.member_id = %s
                      AND pts.status = 'Scheduled'
                      AND pts.start_time >= CURRENT_TIMESTAMP
                    ORDER BY pts.start_time
                """, (member_id,))

                sessions = cursor.fetchall()

        # Display member information
        print("\n================================")
        print("         MEMBER DASHBOARD")
        print("================================")
        print("Member ID:", dashboard[0])
        print(f"Name: {dashboard[1]} {dashboard[2]}")

        # Display latest health metrics
        print("\n===== Latest Health Metrics =====")

        if dashboard[6] is None:
            print("No health metrics recorded.")
        else:
            print("Height (cm):", dashboard[3])
            print("Weight (kg):", dashboard[4])
            print("Heart Rate (bpm):", dashboard[5])
            print("Recorded At:", dashboard[6])

        # Display active fitness goals
        print("\n===== Active Fitness Goals =====")
        print("Total Active Goals:", dashboard[7])

        if not goals:
            print("No active fitness goals.")
        else:
            for goal in goals:
                print("Goal ID:", goal[0])
                print("Goal Type:", goal[1])
                print("Target Value:", goal[2])
                print("Start Date:", goal[3])
                print("Target Date:", goal[4])

        # Display class participation
        print("\n===== Class Participation =====")
        print("Total Classes Attended:", dashboard[8])

        # Display upcoming training sessions
        print("\n===== Upcoming Personal Training Sessions =====")

        if not sessions:
            print("No upcoming personal training sessions.")
        else:
            for session in sessions:
                print("Session ID:", session[0])
                print(f"Trainer: {session[1]} {session[2]}")
                print("Room:", session[3])
                print("Start Time:", session[4])
                print("End Time:", session[5])

    except psycopg2.Error as error:
        print("Failed to retrieve dashboard:", error)


def member_menu(connection):
    while True:
        print("\n===== Member Menu =====")
        print("1. User Registration")
        print("2. Profile Management")
        print("3. Health History")
        print("4. Dashboard")
        print("5. Return to Main Menu")

        choice = input("Enter your choice: ")

        if choice == "1":
            register_member(connection)

        elif choice == "2":
            profile_management(connection)

        elif choice == "3":
            health_history(connection)

        elif choice == "4":
            member_dashboard(connection)

        elif choice == "5":
            break

        else:
            print("Invalid choice. Please try again.")