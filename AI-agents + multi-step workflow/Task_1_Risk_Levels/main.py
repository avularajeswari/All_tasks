
from executor.execute_tool import execute_tool


def main():

    print("\n===== RISK LEVEL SECURITY SYSTEM =====\n")

    # READ tool
    execute_tool("search_customer")

    print("\n-------------------------\n")

    # WRITE tool
    execute_tool("update_phone")

    print("\n-------------------------\n")

    # DELETE_SEND tool without approval
    execute_tool("delete_customer", approved=False)

    print("\n-------------------------\n")

    # DELETE_SEND tool with approval
    execute_tool("delete_customer", approved=True)

    print("\n===== SYSTEM FINISHED =====")


if __name__ == "__main__":
    main()
