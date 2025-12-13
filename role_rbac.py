# -------------------------------
# ROLE BASED ACCESS CONTROL (RBAC)
# With Login + Multiple Roles + Restrictions
# -------------------------------

# Available permissions for reference
permissions_list = {
    "add_user",
    "delete_user",
    "view_data",
    "edit_data",
    "view_reports"
}

# -------------------------------
# ROLES AND THEIR PERMISSIONS
# -------------------------------
roles = {
    "admin": {"add_user", "delete_user", "view_data", "edit_data", "view_reports"},
    "manager": {"add_user", "view_data", "edit_data", "view_reports", "delete_user"},
    "staff": {"view_data"},
    "guest": {"view_data"},
    "intern": {"view_data"},
}

# -------------------------------
# USERS WITH PASSWORDS + MULTIPLE ROLES
# -------------------------------
users = {
    "mayuk": {"password": "1234", "roles": ["admin"]},
    "kiran": {"password": "kiran12", "roles": ["staff"]},
    "sana": {"password": "sana@1", "roles": ["manager"]},
    "guest1": {"password": "0000", "roles": ["guest"]},
}

# Track allowed & denied attempts
action_counter = {}
denied_attempts = {}


# -------------------------------
# LOGIN FUNCTION
# -------------------------------
def login():
    print("------ LOGIN ------")
    username = input("Enter username: ")
    password = input("Enter password: ")

    if username in users and users[username]["password"] == password:
        print("Login successful!\n")
        return username
    else:
        print("Login failed!\n")
        return None


# -------------------------------
# CHECK PERMISSION FUNCTION
# -------------------------------
def has_permission(username, action):

    # Invalid action check
    if action not in permissions_list:
        print(" Invalid action. Action not recognized.")
        return False

    # User not found
    if username not in users:
        print("Unknown user.")
        return False

    # Combine permissions from all user roles
    user_roles = users[username]["roles"]
    user_permissions = set()

    for r in user_roles:
        if r in roles:
            user_permissions |= roles[r]

    # Special Rule: manager cannot delete admin
    if action == "delete_user" and "manager" in user_roles:
        target = input("Enter user to delete: ")
        if target in users and "admin" in users[target]["roles"]:
            print(" Managers cannot delete admins!")
            return False

    # Check permission
    if action in user_permissions:
        # Count allowed action
        action_counter[username] = action_counter.get(username, 0) + 1
        print(f" Allowed. Count = {action_counter[username]}")
        return True
    else:
        # Count denied attempt
        denied_attempts[username] = denied_attempts.get(username, 0) + 1
        print(f" Permission Denied!")

        # Warning after 3 denied attempts
        if denied_attempts[username] >= 3:
            print("⚠ WARNING: Too many denied attempts!")
        return False


# -------------------------------
# SHOW PERMISSIONS OF A USER
# -------------------------------
def show_permissions(username):
    if username not in users:
        print("User not found.")
        return

    print(f"\nPermissions of {username}:")
    user_roles = users[username]["roles"]
    perms = set()

    for r in user_roles:
        perms |= roles.get(r, set())

    for p in perms:
        print("- " + p)
    print()


# -------------------------------
# CHANGE USER ROLE (admin & manager only)
# -------------------------------
def change_role(current_user, target_user, new_role):

    if current_user not in users:
        print("Invalid user")
        return

    # Only admin or manager can change roles
    if "admin" not in users[current_user]["roles"] and "manager" not in users[current_user]["roles"]:
        print(" Only admin or manager can change roles.")
        return

    if target_user not in users:
        print(" Target user not found.")
        return

    users[target_user]["roles"] = [new_role]
    print(f" Role of {target_user} changed to {new_role}.")


# -------------------------------
# ADD ROLE (Admin only)
# -------------------------------
def add_role(username, role_name, permissions):
    if "admin" not in users[username]["roles"]:
        print(" Only admins can add new roles.")
        return

    roles[role_name] = set(permissions)
    print(f" Role '{role_name}' created successfully!")


# -------------------------------
# MAIN PROGRAM
# -------------------------------
current_user = login()

if current_user:
    print("You are logged in as:", current_user)

    while True:
        print("\n1. Check permission")
        print("2. Show my permissions")
        print("3. Change role of a user")
        print("4. Add new role")
        print("5. Exit\n")

        choice = input("Choose option: ")

        if choice == "1":
            action = input("Enter action: ")
            has_permission(current_user, action)

        elif choice == "2":
            show_permissions(current_user)

        elif choice == "3":
            target = input("Enter username to change role: ")
            new_role = input("Enter new role: ")
            change_role(current_user, target, new_role)

        elif choice == "4":
            role = input("Enter new role name: ")
            perms = input("Enter permissions (comma separated): ").split(",")
            add_role(current_user, role, perms)

        elif choice == "5":
            print("Exiting...")
            break

        else:
            print("Invalid choice!")
