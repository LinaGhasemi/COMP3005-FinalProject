from database import get_connection
from member import member_menu
from trainer import trainer_menu
from admin import admin_menu


def main():
    connection = None

    try:
        connection = get_connection()
        print("Successfully connected to PostgreSQL!")

        while True:
            print("\n========================================")
            print("Health and Fitness Club Management System")
            print("========================================")
            print("1. Member")
            print("2. Trainer")
            print("3. Admin")
            print("4. Exit")

            choice = input("\nEnter your choice: ")

            if choice == "1":
                member_menu(connection)

            elif choice == "2":
                trainer_menu(connection)

            elif choice == "3":
                admin_menu(connection)

            elif choice == "4":
                print("Exiting application.")
                break

            else:
                print("Invalid choice. Please try again.")

    except Exception as error:
        print("Error:", error)

    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()