import psycopg2

def member_lookup(connection, trainer_id):
    print("\n===== Member Lookup =====")

    search_name = input("Enter member name: ").strip().lower()

    if not search_name:
        print("Please enter a member name.")
        return

    try:
        with connection:
            with connection.cursor() as cursor:

                # Search for members assigned to this trainer
                cursor.execute("""
                    SELECT m.member_id,
                           m.first_name,
                           m.last_name
                    FROM Member m
                    WHERE (
                        LOWER(m.first_name) LIKE %s
                        OR LOWER(m.last_name) LIKE %s
                        OR LOWER(m.first_name || ' ' ||
                                 m.last_name) LIKE %s
                    )
                    AND EXISTS (
                        SELECT 1
                        FROM PersonalTrainingSession pts
                        WHERE pts.member_id = m.member_id
                          AND pts.trainer_id = %s
                          AND pts.status <> 'Cancelled'
                    )
                    ORDER BY m.first_name, m.last_name
                """, (
                    f"%{search_name}%",
                    f"%{search_name}%",
                    f"%{search_name}%",
                    trainer_id
                ))

                members = cursor.fetchall()

                if not members:
                    print("No matching assigned members found.")
                    return

                for member in members:
                    member_id = member[0]

                    print("\n==============================")
                    print("Member ID:", member_id)
                    print(f"Name: {member[1]} {member[2]}")

                    # Retrieve latest health metrics
                    cursor.execute("""
                        SELECT height, weight, heart_rate,
                               recorded_at
                        FROM MemberDashboardView
                        WHERE member_id = %s
                    """, (member_id,))

                    metrics = cursor.fetchone()

                    print("\n===== Latest Health Metrics =====")

                    if metrics is None or metrics[3] is None:
                        print("No health metrics recorded.")
                    else:
                        print("Height (cm):", metrics[0])
                        print("Weight (kg):", metrics[1])
                        print("Heart Rate (bpm):", metrics[2])
                        print("Recorded At:", metrics[3])

                    # Retrieve active fitness goals
                    cursor.execute("""
                        SELECT goal_id, goal_type,
                               target_value, start_date,
                               target_date
                        FROM FitnessGoal
                        WHERE member_id = %s
                          AND status = 'Active'
                        ORDER BY goal_id
                    """, (member_id,))

                    goals = cursor.fetchall()

                    print("\n===== Active Fitness Goals =====")
                    if not goals:
                        print("No active fitness goals.")
                    else:
                        for goal in goals:
                        
                            print("Goal ID:", goal[0])
                            print("Goal Type:", goal[1])
                            print("Target Value:", goal[2])
                            print("Start Date:", goal[3])
                            print("Target Date:", goal[4])

    except psycopg2.Error as error:
        print("Member lookup failed:", error)


def schedule_view(connection, trainer_id):
    print("\n===== Trainer Schedule =====")

    try:
        with connection:
            with connection.cursor() as cursor:

                # Retrieve assigned fitness classes
                cursor.execute("""
                    SELECT fc.class_id,
                           fc.class_name,
                           r.room_name,
                           fc.start_time,
                           fc.end_time,
                           fc.capacity,
                           fc.status
                    FROM FitnessClass fc
                    JOIN Room r
                        ON fc.room_id = r.room_id
                    WHERE fc.trainer_id = %s
                    ORDER BY fc.start_time
                """, (trainer_id,))

                classes = cursor.fetchall()

                # Retrieve upcoming personal training sessions
                cursor.execute("""
                    SELECT pts.session_id,
                           m.first_name,
                           m.last_name,
                           r.room_name,
                           pts.start_time,
                           pts.end_time,
                           pts.status
                    FROM PersonalTrainingSession pts
                    JOIN Member m
                        ON pts.member_id = m.member_id
                    JOIN Room r
                        ON pts.room_id = r.room_id
                    WHERE pts.trainer_id = %s
                      AND pts.status = 'Scheduled'
                      AND pts.start_time >= CURRENT_TIMESTAMP
                    ORDER BY pts.start_time
                """, (trainer_id,))

                sessions = cursor.fetchall()

        # Display assigned fitness classes
        print("\n===== Assigned Fitness Classes =====")

        if not classes:
            print("No assigned fitness classes.")
        else:
            for fitness_class in classes:
                print("Class ID:", fitness_class[0])
                print("Class Name:", fitness_class[1])
                print("Room:", fitness_class[2])
                print("Start Time:", fitness_class[3])
                print("End Time:", fitness_class[4])
                print("Capacity:", fitness_class[5])
                print("Status:", fitness_class[6])

        # Display upcoming personal training sessions
        print("\n===== Upcoming Personal Training Sessions =====")

        if not sessions:
            print("No upcoming personal training sessions.")
        else:
            for session in sessions:
                print("Session ID:", session[0])
                print(f"Member: {session[1]} {session[2]}")
                print("Room:", session[3])
                print("Start Time:", session[4])
                print("End Time:", session[5])
                print("Status:", session[6])

    except psycopg2.Error as error:
        print("Failed to retrieve schedule:", error)


def trainer_menu(connection):
    print("\n===== Trainer Identification =====")

    try:
        trainer_id = int(input("Enter your Trainer ID: "))

    except ValueError:
        print("Invalid Trainer ID.")
        return

    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT first_name, last_name
                    FROM Trainer
                    WHERE trainer_id = %s
                """, (trainer_id,))

                trainer = cursor.fetchone()

    except psycopg2.Error as error:
        print("Failed to retrieve trainer:", error)
        return

    if trainer is None:
        print("Trainer not found.")
        return

    print(f"Welcome, {trainer[0]} {trainer[1]}!")

    while True:
        print("\n===== Trainer Menu =====")
        print("1. Member Lookup")
        print("2. Schedule View")
        print("3. Return to Main Menu")

        choice = input("Enter your choice: ")

        if choice == "1":
            member_lookup(connection, trainer_id)

        elif choice == "2":
            schedule_view(connection, trainer_id)

        elif choice == "3":
            break

        else:
            print("Invalid choice. Please try again.")