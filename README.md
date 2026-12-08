# Build Command Diff

Compare C/C++ compilation databases to review compiler flag, working directory, and source file changes. Each JSON Lines record lists additions and removals for a source file, including multiple invocations of the same source.

```sh
python build_command_diff.py before/compile_commands.json after/compile_commands.json
python build_command_diff.py old.json new.json --before-root /checkout/old --after-root /checkout/new
```

Requires Python 3.10+ and no additional packages. Roots normalize source and working directory paths across checkouts. Compiler arguments and command strings are compared verbatim. Each invocation is emitted as an array containing the working directory, the representation (arguments or command), and its value. Commands are read as data. Repeated identical invocations are collapsed.

Exit codes are 0 for no changes, 1 for changes, and 2 for invalid arguments or input.
