import sys


def main():
    while True:
        PATH = "/usr/bin:/usr/local/bin:"
        available_commands = ["exit", "echo", "type"]
        cmd = input("$ ")
        if cmd == "exit":
            break
        if cmd[0:4] == "echo":
            args = cmd[5:]
            print(f"{args}")
            continue
        if cmd[0:4] == "type":
            args = cmd[5:]
            if args in available_commands:
                print(f"{args} is a shell builtin")
            if args in PATH:
                print(f"{args} is {PATH}")
            else:
                print(f"{args}: not found")



        else:
            print(f"{cmd}: command not found")

if __name__ == "__main__":
    main()
