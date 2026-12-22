# Day 1 Environment Setup Part 1

## ANSWERS

### Installed Python Versions

cpython-3.14.10-macos-aarch64-none                  /Users/louisc/.local/share/uv/python/cpython-3.14-macos-aarch64-none/bin/python3.14
cpython-3.14.10+freethreaded-macos-aarch64-none     <download available></download>
cpython-3.14.6-macos-aarch64-none                   /opt/homebrew/bin/python3.14 -> ../Cellar/python@3.14/3.14.6/bin/python3.14
cpython-3.14.6-macos-aarch64-none                   /opt/homebrew/bin/python3 -> ../Cellar/python@3.14/3.14.6/bin/python3
cpython-3.13.18-macos-aarch64-none                  <download available></download>
cpython-3.13.18+freethreaded-macos-aarch64-none     <download available></download>
cpython-3.12.16-macos-aarch64-none                  <download available></download>
cpython-3.12.3-macos-aarch64-none                   /usr/local/bin/python3.12 -> ../../../Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12
cpython-3.12.3-macos-aarch64-none                   /usr/local/bin/python3 -> ../../../Library/Frameworks/Python.framework/Versions/3.12/bin/python3
cpython-3.12.3-macos-aarch64-none                   /Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12
cpython-3.12.3-macos-aarch64-none                   /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 -> python3.12
cpython-3.11.18-macos-aarch64-none                  <download available></download>
cpython-3.11.14-macos-aarch64-none                  /Users/louisc/.local/bin/python3.11 -> /Users/louisc/.local/share/uv/python/cpython-3.11-macos-aarch64-none/bin/python3.11
cpython-3.11.14-macos-aarch64-none                  /Users/louisc/.local/share/uv/python/cpython-3.11-macos-aarch64-none/bin/python3.11
cpython-3.10.22-macos-aarch64-none                  <download available></download>
cpython-3.9.25-macos-aarch64-none                   <download available></download>
cpython-3.9.6-macos-aarch64-none                    /usr/bin/python3
cpython-3.8.20-macos-aarch64-none                   <download available></download>
pypy-3.12.15-macos-aarch64-none                     <download available></download>
pypy-3.11.17-macos-aarch64-none                     <download available></download>
pypy-3.10.16-macos-aarch64-none                     <download available></download>
pypy-3.9.19-macos-aarch64-none                      <download available></download>
pypy-3.8.16-macos-aarch64-none                      <download available></download>
graalpy-3.13.0-macos-aarch64-none                   <download available></download>
graalpy-3.12.0-macos-aarch64-none                   <download available></download>
graalpy-3.11.0-macos-aarch64-none                   <download available></download>
graalpy-3.10.0-macos-aarch64-none                   <download available></download>
graalpy-3.8.5-macos-aarch64-none                    <download available></download>

## Homework Answers

The differences between the python3.14 command and the uv command are as follows:

1. The system referred to by the sys module is different for each command.
2. The prefixes VARY in the venv and MATCH in the apple call (aside from the reroute done to the dev tools location).

### Verifications

#### Apple

/usr/bin/python3 env_report.py
Generating Environment Report...

Interpreter Path:   /Library/Developer/CommandLineTools/usr/bin/python3
Version:            3.9.6
Platform:           Darwin
Architecture:       arm64
Implementation:     cpython
Packages Path:      /Library/Python/3.9/site-packages
In Venv:            Not running in a virtual environment.

First 5 Import Search Path:
Directory           #1: /Users/louisc/Documents/Python Course/days/day1_env_setup_part1
Directory           #2: /Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/lib/python39.zip
Directory           #3: /Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/lib/python3.9
Directory           #4: /Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/lib/python3.9/lib-dynload
Directory           #5: /Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/lib/python3.9/site-packages

Environment Report Generation Complete.

#### uv run

uv run env_report.py
Generating Environment Report...

Interpreter Path:   /Users/louisc/.local/share/uv/python/cpython-3.14-macos-aarch64-none/bin/python3.14
Version:            3.14.10
Platform:           Darwin
Architecture:       arm64
Implementation:     cpython
Packages Path:      /Users/louisc/.local/share/uv/python/cpython-3.14.10-macos-aarch64-none/lib/python3.14/site-packages
In Venv:            Not running in a virtual environment.

First 5 Import Search Path:
Directory           #1: /Users/louisc/Documents/Python Course/days/day1_env_setup_part1
Directory           #2: /Users/louisc/.local/share/uv/python/cpython-3.14.10-macos-aarch64-none/lib/python314.zip
Directory           #3: /Users/louisc/.local/share/uv/python/cpython-3.14.10-macos-aarch64-none/lib/python3.14
Directory           #4: /Users/louisc/.local/share/uv/python/cpython-3.14.10-macos-aarch64-none/lib/python3.14/lib-dynload
Directory           #5: /Users/louisc/.local/share/uv/python/cpython-3.14.10-macos-aarch64-none/lib/python3.14/site-packages

Environment Report Generation Complete.

#### Inside Virtual Environment

This is tomorrow's homework. Not covered yet.

## HOW MUCH TIME?

1.5 hour

## WHAT BROKE?

The formatting was a struggle but with your explanations, I figured it out in the end.

## WHAT I AM UNSURE ABOUT?

I am able to use the sys, platform, and sysconfig modules but I am not familiar enough yet to know what is in each naturally.
