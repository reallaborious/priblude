<!-- Version: 0.0.1 -->
# Priblude

Priblude opens a menu at the mouse pointer. Each folder becomes a submenu.
Choose a file to copy its text, then paste it into another application.
The menu closes after one selection. Press Esc to cancel.

## Windows 11

Install 64-bit Python 3.12 with the Python launcher. Extract the repository
ZIP or clone it, then open PowerShell in the folder containing `priblude.py`.
Run each line in order.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\priblude.py
```

Windows uses the `menu` folder beside the script by default. To use your
own snippets, pass a folder as the last argument.

```powershell
.\.venv\Scripts\python.exe .\priblude.py "$HOME\My snippets"
```

For a keyboard shortcut, create a desktop shortcut and use the following
target, replacing both example paths with your installation paths.

```text
"C:\Tools\priblude\.venv\Scripts\pythonw.exe" "C:\Tools\priblude\priblude.py" -q
```

In the shortcut's **Properties**, set **Shortcut key** and click **OK**.
The shortcut runs without a console. To check it, select a snippet and
press Ctrl+V in Notepad after the menu closes.

## Linux

Install `xclip` for X11 clipboard and middle-click paste. From the project
directory, run the following commands.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python priblude.py
```

Linux defaults to `./menu` in the working directory. As on Windows, you can
pass a different directory or use `-h` for help.

## Snippets

Save snippets as UTF-8 text. Priblude removes one final line break, if
present. To include a trailing line break when pasting, end the file with
two line breaks. Files without a final line break keep their last character.

The bundled examples mostly contain Linux commands. Priblude copies them
as text and never runs them. Review commands before executing them.
Use `-q` to keep snippet text out of the console log.

You can also call `priblude.show_menu(path)` from Python.
