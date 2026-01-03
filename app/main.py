import sys


def main():
    while True:
        cmd = input("$ ")
        available_commands = ["exit"]
        if cmd not in available_commands:
            print(f"{cmd}: command not found")
        else:
            break

if __name__ == "__main__":
    main()
