import psycopg2
from datetime import datetime


def view_equipment(connection):
    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT e.equipment_id,
                           e.equipment_name,
                           r.room_name,
                           e.equipment_status
                    FROM Equipment e
                    JOIN Room r
                        ON e.room_id = r.room_id
                    ORDER BY e.equipment_id
                """)

                equipment = cursor.fetchall()

        print("\n===== Equipment List =====")

        if not equipment:
            print("No equipment found.")
            return

        for item in equipment:
            print("\nEquipment ID:", item[0])
            print("Equipment Name:", item[1])
            print("Room:", item[2])
            print("Equipment Status:", item[3])

    except psycopg2.Error as error:
        print("Failed to retrieve equipment:", error)


def view_maintenance_records(connection):
    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT mr.maintenance_id,
                           e.equipment_name,
                           mr.issue_description,
                           mr.reported_date,
                           mr.repair_status,
                           mr.assigned_to_name,
                           mr.resolved_date
                    FROM MaintenanceRecord mr
                    JOIN Equipment e
                        ON mr.equipment_id = e.equipment_id
                    ORDER BY mr.maintenance_id
                """)

                records = cursor.fetchall()

        print("\n===== Maintenance Records =====")

        if not records:
            print("No maintenance records found.")
            return

        for record in records:
            print("\nMaintenance ID:", record[0])
            print("Equipment Name:", record[1])
            print("Issue Description:", record[2])
            print("Reported Date:", record[3])
            print("Repair Status:", record[4])
            print("Assigned To:", record[5] or "Unassigned")
            print("Resolved Date:", record[6] or "Not resolved")

    except psycopg2.Error as error:
        print("Failed to retrieve maintenance records:", error)


def report_equipment_issue(connection):
    view_equipment(connection)

    print("\n===== Report Equipment Issue =====")

    try:
        equipment_id = int(input("Enter Equipment ID: "))

    except ValueError:
        print("Invalid Equipment ID.")
        return

    issue_description = input("Issue description: ").strip()

    assigned_to = input(
        "Assigned to (optional): "
    ).strip()

    if not issue_description:
        print("Issue description is required.")
        return

    try:
        with connection:
            with connection.cursor() as cursor:

                # Verify that the equipment exists
                cursor.execute("""
                    SELECT equipment_id
                    FROM Equipment
                    WHERE equipment_id = %s
                """, (equipment_id,))

                if cursor.fetchone() is None:
                    print("Equipment not found.")
                    return

                # Create a new maintenance record
                cursor.execute("""
                    INSERT INTO MaintenanceRecord
                    (equipment_id, issue_description,
                     assigned_to_name)
                    VALUES (%s, %s, %s)
                    RETURNING maintenance_id
                """, (
                    equipment_id,
                    issue_description,
                    assigned_to or None
                ))

                maintenance_id = cursor.fetchone()[0]

                # Update equipment status
                cursor.execute("""
                    UPDATE Equipment
                    SET equipment_status = 'Needs Maintenance'
                    WHERE equipment_id = %s
                      AND equipment_status = 'Operational'
                """, (equipment_id,))

        print("Equipment issue reported successfully!")
        print("Maintenance ID:", maintenance_id)

    except psycopg2.Error as error:
        print("Failed to report equipment issue:", error)


def update_maintenance_record(connection):
    view_maintenance_records(connection)

    print("\n===== Update Maintenance Record =====")
    print("Leave a field blank to keep its current value.")

    try:
        maintenance_id = int(input("Enter Maintenance ID: "))

    except ValueError:
        print("Invalid Maintenance ID.")
        return

    assigned_to = input("New assigned person: ").strip()

    repair_status = input(
        "New repair status (Reported/In Progress/Resolved): "
    ).strip().title()

    if repair_status and repair_status not in (
        "Reported", "In Progress", "Resolved"
    ):
        print("Invalid repair status.")
        return

    try:
        with connection:
            with connection.cursor() as cursor:

                # Update the maintenance record
                cursor.execute("""
                    UPDATE MaintenanceRecord
                    SET assigned_to_name =
                            COALESCE(%s, assigned_to_name),
                        repair_status =
                            COALESCE(%s, repair_status),
                        resolved_date = CASE
                            WHEN %s = 'Resolved'
                                THEN COALESCE(
                                    resolved_date, CURRENT_DATE
                                )
                            WHEN %s IN ('Reported', 'In Progress')
                                THEN NULL
                            ELSE resolved_date
                        END
                    WHERE maintenance_id = %s
                    RETURNING equipment_id
                """, (
                    assigned_to or None,
                    repair_status or None,
                    repair_status or None,
                    repair_status or None,
                    maintenance_id
                ))

                record = cursor.fetchone()

                if record is None:
                    print("Maintenance record not found.")
                    return

                equipment_id = record[0]

                # Synchronize equipment status with open repairs
                if repair_status:
                    cursor.execute("""
                        UPDATE Equipment
                        SET equipment_status = CASE
                            WHEN equipment_status = 'Out of Service'
                                THEN 'Out of Service'

                            WHEN EXISTS (
                                SELECT 1
                                FROM MaintenanceRecord
                                WHERE equipment_id = %s
                                  AND repair_status = 'In Progress'
                            ) THEN 'Under Repair'

                            WHEN EXISTS (
                                SELECT 1
                                FROM MaintenanceRecord
                                WHERE equipment_id = %s
                                  AND repair_status = 'Reported'
                            ) THEN 'Needs Maintenance'

                            ELSE 'Operational'
                        END
                        WHERE equipment_id = %s
                    """, (
                        equipment_id,
                        equipment_id,
                        equipment_id
                    ))

        print("Maintenance record updated successfully!")

    except psycopg2.Error as error:
        print("Failed to update maintenance record:", error)


def update_equipment_status(connection):
    view_equipment(connection)

    print("\n===== Update Equipment Status =====")

    try:
        equipment_id = int(input("Enter Equipment ID: "))

    except ValueError:
        print("Invalid Equipment ID.")
        return

    print("Available equipment statuses:")
    print("1. Operational")
    print("2. Needs Maintenance")
    print("3. Under Repair")
    print("4. Out of Service")

    choice = input("Enter status choice: ")

    statuses = {
        "1": "Operational",
        "2": "Needs Maintenance",
        "3": "Under Repair",
        "4": "Out of Service"
    }

    if choice not in statuses:
        print("Invalid equipment status.")
        return

    new_status = statuses[choice]

    try:
        with connection:
            with connection.cursor() as cursor:

                # Check for unresolved maintenance
                if new_status == "Operational":
                    cursor.execute("""
                        SELECT COUNT(*)
                        FROM MaintenanceRecord
                        WHERE equipment_id = %s
                          AND repair_status <> 'Resolved'
                    """, (equipment_id,))

                    unresolved = cursor.fetchone()[0]

                    if unresolved > 0:
                        print(
                            "Cannot mark equipment as operational "
                            "while unresolved maintenance records exist."
                        )
                        return

                cursor.execute("""
                    UPDATE Equipment
                    SET equipment_status = %s
                    WHERE equipment_id = %s
                """, (new_status, equipment_id))

                updated = cursor.rowcount

        if updated == 0:
            print("Equipment not found.")
        else:
            print("Equipment status updated successfully!")

    except psycopg2.Error as error:
        print("Failed to update equipment status:", error)


def equipment_maintenance(connection):
    while True:
        print("\n===== Equipment Maintenance =====")
        print("1. View Equipment")
        print("2. View Maintenance Records")
        print("3. Report Equipment Issue")
        print("4. Update Maintenance Record")
        print("5. Update Equipment Status")
        print("6. Return to Admin Menu")

        choice = input("Enter your choice: ")

        if choice == "1":
            view_equipment(connection)

        elif choice == "2":
            view_maintenance_records(connection)

        elif choice == "3":
            report_equipment_issue(connection)

        elif choice == "4":
            update_maintenance_record(connection)

        elif choice == "5":
            update_equipment_status(connection)

        elif choice == "6":
            break

        else:
            print("Invalid choice. Please try again.")


def view_fitness_classes(connection):
    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT fc.class_id,
                           fc.class_name,
                           t.first_name,
                           t.last_name,
                           r.room_name,
                           fc.start_time,
                           fc.end_time,
                           fc.capacity,
                           fc.status
                    FROM FitnessClass fc
                    JOIN Trainer t
                        ON fc.trainer_id = t.trainer_id
                    JOIN Room r
                        ON fc.room_id = r.room_id
                    ORDER BY fc.class_id
                """)

                classes = cursor.fetchall()

        print("\n===== Fitness Classes =====")

        if not classes:
            print("No fitness classes found.")
            return

        for fitness_class in classes:
            print("\nClass ID:", fitness_class[0])
            print("Class Name:", fitness_class[1])
            print(f"Trainer: {fitness_class[2]} {fitness_class[3]}")
            print("Room:", fitness_class[4])
            print("Start Time:", fitness_class[5])
            print("End Time:", fitness_class[6])
            print("Capacity:", fitness_class[7])
            print("Status:", fitness_class[8])

    except psycopg2.Error as error:
        print("Failed to retrieve fitness classes:", error)


def view_trainers(connection):
    with connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT trainer_id, first_name,
                       last_name, specialization
                FROM Trainer
                ORDER BY trainer_id
            """)

            trainers = cursor.fetchall()

    print("\n===== Trainers =====")

    for trainer in trainers:
        print("\nTrainer ID:", trainer[0])
        print(f"Name: {trainer[1]} {trainer[2]}")
        print("Specialization:", trainer[3])


def view_rooms(connection):
    with connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT room_id, room_name,
                       capacity, room_type
                FROM Room
                ORDER BY room_id
            """)

            rooms = cursor.fetchall()

    print("\n===== Rooms =====")

    for room in rooms:
        print("\nRoom ID:", room[0])
        print("Room Name:", room[1])
        print("Capacity:", room[2])
        print("Room Type:", room[3])


def check_schedule_conflict(cursor, trainer_id, room_id,
                            start_time, end_time,
                            class_id=None):

    # Check conflicts with existing fitness classes
    cursor.execute("""
        SELECT class_id, class_name
        FROM FitnessClass
        WHERE status <> 'Cancelled'
          AND (trainer_id = %s OR room_id = %s)
          AND start_time < %s
          AND end_time > %s
          AND (%s IS NULL OR class_id <> %s)
    """, (
        trainer_id,
        room_id,
        end_time,
        start_time,
        class_id,
        class_id
    ))

    conflicting_class = cursor.fetchone()

    if conflicting_class is not None:
        return (
            "Scheduling conflict with fitness class: "
            + conflicting_class[1]
        )

    # Check conflicts with personal training sessions
    cursor.execute("""
        SELECT session_id
        FROM PersonalTrainingSession
        WHERE status <> 'Cancelled'
          AND (trainer_id = %s OR room_id = %s)
          AND start_time < %s
          AND end_time > %s
    """, (
        trainer_id,
        room_id,
        end_time,
        start_time
    ))

    conflicting_session = cursor.fetchone()

    if conflicting_session is not None:
        return (
            "Scheduling conflict with personal training "
            f"session ID: {conflicting_session[0]}"
        )

    return None


def create_fitness_class(connection):
    print("\n===== Create Fitness Class =====")

    try:
        view_trainers(connection)
        view_rooms(connection)

        print("\n===== Enter Class Information =====")

        class_name = input("Class name: ").strip()

        trainer_id = int(input("Trainer ID: "))
        room_id = int(input("Room ID: "))

        start_time = datetime.strptime(
            input("Start time (YYYY-MM-DD HH:MM): "),
            "%Y-%m-%d %H:%M"
        )

        end_time = datetime.strptime(
            input("End time (YYYY-MM-DD HH:MM): "),
            "%Y-%m-%d %H:%M"
        )

        capacity = int(input("Class capacity: "))

    except ValueError:
        print("Invalid input. Check IDs, dates and capacity.")
        return

    except psycopg2.Error as error:
        print("Failed to retrieve trainers or rooms:", error)
        return

    if not class_name:
        print("Class name is required.")
        return

    if end_time <= start_time:
        print("End time must be after start time.")
        return

    if start_time <= datetime.now():
        print("Class start time must be in the future.")
        return

    if capacity <= 0:
        print("Capacity must be positive.")
        return

    try:
        with connection:
            with connection.cursor() as cursor:

                # Prevent concurrent scheduling changes
                cursor.execute("""
                    LOCK TABLE FitnessClass,
                               PersonalTrainingSession
                    IN SHARE ROW EXCLUSIVE MODE
                """)

                # Verify trainer exists
                cursor.execute("""
                    SELECT trainer_id
                    FROM Trainer
                    WHERE trainer_id = %s
                """, (trainer_id,))

                if cursor.fetchone() is None:
                    print("Trainer not found.")
                    return

                # Verify room exists
                cursor.execute("""
                    SELECT room_id
                    FROM Room
                    WHERE room_id = %s
                """, (room_id,))

                if cursor.fetchone() is None:
                    print("Room not found.")
                    return

                # Check trainer and room availability
                conflict = check_schedule_conflict(
                    cursor,
                    trainer_id,
                    room_id,
                    start_time,
                    end_time
                )

                if conflict:
                    print(conflict)
                    return

                # Create the fitness class
                cursor.execute("""
                    INSERT INTO FitnessClass
                    (class_name, trainer_id, room_id,
                     start_time, end_time, capacity)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING class_id
                """, (
                    class_name,
                    trainer_id,
                    room_id,
                    start_time,
                    end_time,
                    capacity
                ))

                class_id = cursor.fetchone()[0]

        print("Fitness class created successfully!")
        print("Class ID:", class_id)

    except psycopg2.Error as error:
        print("Failed to create fitness class:", error)


def reschedule_fitness_class(connection):
    view_fitness_classes(connection)

    print("\n===== Reschedule Fitness Class =====")

    try:
        class_id = int(input("Enter Class ID: "))

        view_trainers(connection)
        view_rooms(connection)

        print("\n===== Enter New Class Information =====")

        trainer_id = int(input("New Trainer ID: "))
        room_id = int(input("New Room ID: "))

        start_time = datetime.strptime(
            input("New start time (YYYY-MM-DD HH:MM): "),
            "%Y-%m-%d %H:%M"
        )

        end_time = datetime.strptime(
            input("New end time (YYYY-MM-DD HH:MM): "),
            "%Y-%m-%d %H:%M"
        )

        capacity = int(input("New class capacity: "))

    except ValueError:
        print("Invalid input. Check IDs, dates and capacity.")
        return

    except psycopg2.Error as error:
        print("Failed to retrieve trainers or rooms:", error)
        return

    if end_time <= start_time:
        print("End time must be after start time.")
        return

    if start_time <= datetime.now():
        print("Class start time must be in the future.")
        return

    if capacity <= 0:
        print("Capacity must be positive.")
        return

    try:
        with connection:
            with connection.cursor() as cursor:

                cursor.execute("""
                    LOCK TABLE FitnessClass,
                               PersonalTrainingSession,
                               ClassRegistration
                    IN SHARE ROW EXCLUSIVE MODE
                """)

                # Verify class exists
                cursor.execute("""
                    SELECT status
                    FROM FitnessClass
                    WHERE class_id = %s
                """, (class_id,))

                fitness_class = cursor.fetchone()

                if fitness_class is None:
                    print("Fitness class not found.")
                    return

                if fitness_class[0] != "Scheduled":
                    print("Only scheduled classes can be rescheduled.")
                    return

                # Verify trainer exists
                cursor.execute("""
                    SELECT trainer_id
                    FROM Trainer
                    WHERE trainer_id = %s
                """, (trainer_id,))

                if cursor.fetchone() is None:
                    print("Trainer not found.")
                    return

                # Verify room exists
                cursor.execute("""
                    SELECT room_id
                    FROM Room
                    WHERE room_id = %s
                """, (room_id,))

                if cursor.fetchone() is None:
                    print("Room not found.")
                    return

                # Check existing registrations
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM ClassRegistration
                    WHERE class_id = %s
                      AND attendance_status <> 'Cancelled'
                """, (class_id,))

                registration_count = cursor.fetchone()[0]

                if capacity < registration_count:
                    print(
                        "Capacity cannot be smaller than "
                        "the number of existing registrations."
                    )
                    return

                # Check scheduling conflicts
                conflict = check_schedule_conflict(
                    cursor,
                    trainer_id,
                    room_id,
                    start_time,
                    end_time,
                    class_id
                )

                if conflict:
                    print(conflict)
                    return

                # Update the existing class
                cursor.execute("""
                    UPDATE FitnessClass
                    SET trainer_id = %s,
                        room_id = %s,
                        start_time = %s,
                        end_time = %s,
                        capacity = %s
                    WHERE class_id = %s
                """, (
                    trainer_id,
                    room_id,
                    start_time,
                    end_time,
                    capacity,
                    class_id
                ))

        print("Fitness class rescheduled successfully!")

    except psycopg2.Error as error:
        print("Failed to reschedule fitness class:", error)


def cancel_fitness_class(connection):
    view_fitness_classes(connection)

    print("\n===== Cancel Fitness Class =====")

    try:
        class_id = int(input("Enter Class ID: "))

    except ValueError:
        print("Invalid Class ID.")
        return

    confirmation = input(
        "Are you sure you want to cancel this class? (yes/no): "
    ).strip().lower()

    if confirmation != "yes":
        print("Cancellation aborted.")
        return

    try:
        with connection:
            with connection.cursor() as cursor:

                cursor.execute("""
                    LOCK TABLE FitnessClass,
                               ClassRegistration
                    IN SHARE ROW EXCLUSIVE MODE
                """)

                # Verify class exists
                cursor.execute("""
                    SELECT status
                    FROM FitnessClass
                    WHERE class_id = %s
                """, (class_id,))

                fitness_class = cursor.fetchone()

                if fitness_class is None:
                    print("Fitness class not found.")
                    return

                if fitness_class[0] != "Scheduled":
                    print("Only scheduled classes can be cancelled.")
                    return

                # Cancel the fitness class
                cursor.execute("""
                    UPDATE FitnessClass
                    SET status = 'Cancelled'
                    WHERE class_id = %s
                """, (class_id,))

                # Cancel outstanding registrations
                cursor.execute("""
                    UPDATE ClassRegistration
                    SET attendance_status = 'Cancelled'
                    WHERE class_id = %s
                      AND attendance_status = 'Registered'
                """, (class_id,))

                cancelled_registrations = cursor.rowcount

        print("Fitness class cancelled successfully!")
        print("Cancelled registrations:", cancelled_registrations)

    except psycopg2.Error as error:
        print("Failed to cancel fitness class:", error)


def class_management(connection):
    while True:
        print("\n===== Class Management =====")
        print("1. View Fitness Classes")
        print("2. Create Fitness Class")
        print("3. Reschedule Fitness Class")
        print("4. Cancel Fitness Class")
        print("5. Return to Admin Menu")

        choice = input("Enter your choice: ")

        if choice == "1":
            view_fitness_classes(connection)

        elif choice == "2":
            create_fitness_class(connection)

        elif choice == "3":
            reschedule_fitness_class(connection)

        elif choice == "4":
            cancel_fitness_class(connection)

        elif choice == "5":
            break

        else:
            print("Invalid choice. Please try again.")



def admin_menu(connection):
    while True:
        print("\n===== Admin Menu =====")
        print("1. Equipment Maintenance")
        print("2. Class Management")
        print("3. Return to Main Menu")

        choice = input("Enter your choice: ")

        if choice == "1":
            equipment_maintenance(connection)

        elif choice == "2":
            class_management(connection)

        elif choice == "3":
            break

        else:
            print("Invalid choice. Please try again.")