<!--
Copyright © 2012-2023 jrnl contributors
License: https://www.gnu.org/licenses/gpl-3.0.html
-->

# Getting started

## Installation

The easiest way to install `jrnl` is using
[pipx](https://pipx.pypa.io/stable/installation/)
with [Python](https://www.python.org/) 3.11+:

``` sh
pipx install jrnl
```

!!! tip
     Do not use `sudo` while installing `jrnl`. This may lead to path issues.

The first time you run `jrnl` you will be asked where your journal file
should be created and whether you wish to encrypt it.

## Terminal basics

Open your terminal app to run `jrnl`. It runs a shell, such as Bash, Zsh, or
PowerShell, which reads what you type and starts the program. Type a command
after the shell prompt and press Enter.

- **Arguments and options.** In `jrnl -n 1`, `jrnl` is the command, `-n` is an
  option, and `1` tells it to display one entry. Use `jrnl --help` to see the
  available options.
- **Quoting.** The shell can interpret characters such as `#` and `*` before
  `jrnl` sees them. In Bash, Zsh, and PowerShell, single quotes protect literal
  text. For example, `jrnl -n 1 '#work'` passes `#work` to `jrnl`, which can
  search for that tag if `#` is among your configured tag symbols. For longer
  entries, run `jrnl` first and enter your text when prompted.
- **Configuration.** Settings such as your editor and tag symbols go in your
  [configuration file](reference-config-file.md). Your entries are stored in
  the journals that file points to.
- **Pipes and output.** A pipe (`|`) sends one program's standard output to
  another program. For example, `jrnl -n 20 | more` lets you page through recent
  entries. Use `>` to save standard output to a file, as in
  `jrnl -n 1 --format json > latest.json`. Status messages and errors use
  standard error, so they can still appear in the terminal.

## Quickstart

To make a new entry, just type

``` text
jrnl yesterday: Called in sick. Used the time to clean, and spent 4h on writing my book.
```

and hit return. `yesterday:` will be interpreted as a time stamp.
Everything until the first sentence mark (`.?!:`) will be interpreted as
the title, the rest as the body. In your journal file, the result will
look like this:

``` output
2012-03-29 09:00 Called in sick.
Used the time to clean the house and spent 4h on writing my book.
```

If you just call `jrnl`, you will be prompted to compose your entry -
but you can also [configure](advanced.md) *jrnl* to use your external editor.
