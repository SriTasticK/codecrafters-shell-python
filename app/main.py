import sys
import os
import subprocess
import shlex


def execute_builtin(command, args, available_commands):
    # echo
    if command == "echo":
        return " ".join(args)

    # pwd
    elif command == "pwd":
        return os.getcwd()

    # type
    elif command == "type":
        if not args:
            return "type: missing argument"

        target = args[0]

        if target in available_commands:
            return f"{target} is a shell builtin"

        path = os.environ.get("PATH", "")
        directories = path.split(":")

        for directory in directories:
            filepath = os.path.join(directory, target)

            if os.path.isfile(filepath) and os.access(filepath, os.X_OK):
                return f"{target} is {filepath}"

        return f"{target}: not found"

    return None


def touch_target(target, append):
    """Create or truncate the redirect target even when there's nothing to write.

    This matters for commands that produce no stdout (cd, exit on success, or
    external commands whose stdout is empty). A real shell still creates the
    file — and truncates it if it existed — before the command runs.
    """
    if target is None:
        return
    mode = "a" if append else "w"
    with open(target, mode):
        pass


def write_or_print(text, target, append, stream):
    """Send `text` either to the redirect target or to the given stream.

    `text` is written as-is; callers are responsible for trailing newlines.
    """
    if target is not None:
        mode = "a" if append else "w"
        with open(target, mode) as f:
            f.write(text)
    else:
        stream.write(text)
        stream.flush()


def main():
    while True:
        available_commands = ["exit", "echo", "type", "pwd", "cd"]

        try:
            cmd = input("$ ")
        except EOFError:
            break

        # Parse command safely
        try:
            parts = shlex.split(cmd, posix=True)
        except ValueError as e:
            print(f"shell: {e}")
            continue

        if not parts:
            continue

        # -----------------------------
        # Handle stdout redirection
        # -----------------------------
        # Order matters: check 2-char operators before 1-char, and check the
        # numbered forms (1>>, 1>) explicitly so we don't accidentally match
        # only the shorter operator.

        redirect = False
        append = False
        target = None

        # Two-character operators first
        for op, is_append in (("1>>", True), (">>", True), ("1>", False), (">", False)):
            if op in parts:
                idx = parts.index(op)
                if idx + 1 >= len(parts):
                    print(f"shell: syntax error near unexpected token `{op}`")
                    parts = []
                    break
                redirect = True
                append = is_append
                target = parts[idx + 1]
                parts = parts[:idx]
                break

        if not parts:
            continue

        command = parts[0]
        args = parts[1:] if len(parts) > 1 else []

        # -----------------------------
        # exit
        # -----------------------------

        if command == "exit":
            # If someone wrote `exit > log`, honor the truncate before leaving.
            touch_target(target, append)
            break

        # -----------------------------
        # cd
        # -----------------------------

        elif command == "cd":
            # cd produces no stdout on success; still create/truncate target.
            touch_target(target, append)

            if not args:
                home = os.environ.get("HOME")
                if home:
                    os.chdir(home)
                continue

            path = args[0]

            if path.startswith("~"):
                path = os.path.expanduser(path)

            try:
                os.chdir(path)
            except FileNotFoundError:
                # cd's error message goes to stderr, not the stdout redirect.
                print(f"cd: {path}: No such file or directory", file=sys.stderr)
            except NotADirectoryError:
                print(f"cd: {path}: Not a directory", file=sys.stderr)

            continue

        # -----------------------------
        # Builtins
        # -----------------------------

        output = execute_builtin(command, args, available_commands)

        if output is not None:
            # Builtins are line-oriented: add the trailing newline that print()
            # would normally add.
            write_or_print(output + "\n", target, append, sys.stdout)
            continue

        # -----------------------------
        # External commands
        # -----------------------------

        path = os.environ.get("PATH", "")
        directories = path.split(":")

        found = False

        for directory in directories:
            filepath = os.path.join(directory, command)

            if os.path.isfile(filepath) and os.access(filepath, os.X_OK):

                try:
                    result = subprocess.run(
                        [command] + args,
                        executable=filepath,
                        capture_output=True,
                        text=True,
                    )

                    # stdout: either to the redirect target (truncate/append
                    # even if empty) or to our stdout.
                    if target is not None:
                        write_or_print(result.stdout, target, append, sys.stdout)
                    else:
                        sys.stdout.write(result.stdout)
                        sys.stdout.flush()

                    # stderr: always to terminal until 2> is implemented.
                    if result.stderr:
                        sys.stderr.write(result.stderr)
                        sys.stderr.flush()

                except Exception as e:
                    print(f"shell: {e}", file=sys.stderr)

                found = True
                break

        if not found:
            # "command not found" goes to stderr, and any stdout redirect
            # target must still be created/truncated (empty stdout).
            touch_target(target, append)
            print(f"{command}: command not found", file=sys.stderr)


if __name__ == "__main__":
    main()
