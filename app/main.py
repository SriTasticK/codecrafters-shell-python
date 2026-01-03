import sys


def main():
    while True:
        cmd = input("$ ")
        if cmd == "exit":
            break
        if cmd[0:4] == "echo":
            args = cmd[5:]
            print(f"{args}")
        else:
            print(f"{cmd}: command not found")

if __name__ == "__main__":
    main()
