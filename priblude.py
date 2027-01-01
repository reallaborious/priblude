#! /usr/bin/env python3

import logging
import sys
from pathlib import Path

from PyQt5 import QtGui
from PyQt5.QtWidgets import QApplication, QMenu, QSystemTrayIcon, QStyle

if sys.platform != "win32":
	import xerox

__version__ = "0.0.1"


def menu_constructor(m,d):
	"""
	Construct a hierarchical menu for a given directory structure.

	Parameters:
    m (QMenu): The parent menu instance to which the submenus or actions will be added.
    d (str): The full path to the directory which needs to be observed to construct the menu.

	Returns:
    None: The function modifies the 'm' menu in-place, adding submenus and actions based on the directory content.

	The function recursively explores the directories and files within the specified directory 'd', adding them to the menu 'm' as submenus for directories and actions for files. Actions are connected to a trigger function 'read_file'.
	"""

	entries = sorted(Path(d).iterdir(), key=lambda p: (not p.is_dir(), p.name))
	for path in entries:
		# Qt interprets a single ampersand as a keyboard mnemonic.
		label = path.name.replace("&", "&&")
		if path.is_dir():
			menu_constructor(m.addMenu(label), path)
		elif path.is_file():
			action = m.addAction(label)
			action.triggered.connect(lambda checked, value=path: read_file(value))


def read_file(value):
	"""Copy a UTF-8 snippet, omitting at most one final line break."""
	try:
		text = Path(value).read_text(encoding="utf-8-sig")
	except (OSError, UnicodeError) as error:
		logging.error("Cannot read %s: %s", value, error)
		return

	# Universal newlines convert Windows CRLF to LF before trimming.
	if text.endswith("\n"):
		text = text[:-1]
	logging.info("%s", text)
	if sys.platform == "win32":
		QApplication.clipboard().setText(text)
	else:
		xerox.copy(text, xsel=True)


class RightClickMenu(QMenu):
	"""
    Initializes and constructs a custom right-click context menu.

    This class extends QMenu to create a context menu that initializes by reading a directory 
    structure from a predefined path and using it to build the menu options.

    Parameters:
    - parent (QWidget, optional): The parent widget for this menu. Default is None.
 
    Returns:
    - None: The constructor initializes the menu, it does not return any value.

    Upon initialization, it constructs the context menu by reading from 'menu_dir' (a global variable 
    that should hold the directory path), calls the 'menu_constructor' function to populate the menu,
    and prints the menu construction process to the console.
    """
	
	def __init__(self, menu_dir, parent=None):
		QMenu.__init__(self, '', parent)
		#self.setStyleSheet("{hith: 200px}")
		logging.debug("Begin to construct menu")
		menu_constructor(self,menu_dir)
		logging.debug("Menu construction finished")
		
class SystemTrayIcon(QSystemTrayIcon):
	"""
    System Tray Icon class for creating and managing a system tray application.

    This class extends QSystemTrayIcon to provide functionality specific to the application, such as
    setting custom icons, handling various tray events, and setting up a context menu from the RightClickMenu class.

    Parameters:
    - parent (QWidget, optional): The parent widget of the tray icon. Default is None.

    Upon instantiation, this class sets up the icon, initializes the right-click context menu, and connects signal
    handlers to manage tray icon activations such as double clicks and context menu invocation.
    """

	def __init__(self, menu_dir, parent=None):
		"""
		Initializes a new instance of the SystemTrayIcon class, configuring the icon and the right-click menu.

		Parameters:
		- parent (QWidget, optional): The parent widget of the tray icon. Default is None.
		- menu_dir (string): The directory where the menu files are stored

		During initialization, an icon is set, a custom right-click menu is initialized, and connections 
		are made to handle tray icon activation events. Prints to the console document the steps of the setting process.
		"""
		QSystemTrayIcon.__init__(self, parent)
		self.setIcon(QApplication.style().standardIcon(QStyle.SP_FileDialogContentsView))

		self.right_menu = RightClickMenu(menu_dir=menu_dir)
		self.setContextMenu(self.right_menu)
		logging.debug("Set context menu")

		self.activated.connect(self.onTrayIconActivated)
		logging.debug("onTray activated")

	def s(self):
		"""
        Show the custom context menu at the current cursor position.
        """
		self.right_menu.exec(QtGui.QCursor.pos())
	
	def onTrayIconActivated(self, reason):
		"""
        Handle various tray icon activation reasons.

        Parameters:
        - reason (QSystemTrayIcon.ActivationReason): Enum value describing the reason the tray icon was activated.

        Supported activation reasons include DoubleClick, Unknown, Context, MiddleClick, and Trigger. 
        Outputs a message to the console depending on the reason and potentially shows the context menu.
        """
		if reason == QSystemTrayIcon.DoubleClick:
			logging.debug("doubleclick")
		if reason == QSystemTrayIcon.Unknown:
			logging.debug("Unknown")
		if reason == QSystemTrayIcon.Context:
			logging.debug("Context")
		if reason == QSystemTrayIcon.MiddleClick:
			logging.debug("MiddleClick")
		if reason == QSystemTrayIcon.Trigger:
			logging.debug("Trigger")
			self.right_menu.exec(QtGui.QCursor.pos())

	def welcome(self):
		"""
        Show a welcome message to the user using the system tray notification.
        """
		self.showMessage("Hello", "I should be aware of both buttons")

	def show(self):
		"""
        Show the tray icon and immediately try to execute the context menu.
        
        This function also prints operation messages to the console to track the process.
        """
		QSystemTrayIcon.show(self)
		logging.debug("Begin")
		self.right_menu.exec(QtGui.QCursor.pos())

		logging.debug("end")

def show_menu(menu_dir:str):
	"""
	Initializes and displays a system tray icon application.

	This function creates a QApplication, sets up a system tray icon using the provided
	menu directory, and then makes the tray icon visible on the system tray.

	Args:
	    menu_dir (str): The directory path that contains resources or configurations
	                    necessary for constructing the system tray menu.

	Note:
	    This function specifically requires that a GUI framework like PyQt5 is properly
	    installed and configured in the environment where this code runs, as it uses
	    QApplication and SystemTrayIcon which are components of the PyQt5 library.
	"""
	app = QApplication.instance() or QApplication([])
	tray = SystemTrayIcon(menu_dir=menu_dir)
	logging.debug("SystemTrayIcon finished")
	tray.show()


if __name__ == "__main__":
	import click

	@click.command(context_settings={"help_option_names": ["-h", "--help"]})
	@click.argument("menu_dir", required=False, type=click.Path(exists=True, file_okay=False, readable=True, path_type=Path))
	@click.option('-v','--verbose', is_flag=True, default=False, help="Enable verbose mode.")
	@click.option('-q','--quiet', is_flag=True, default=False, help="Enable quiet mode (only error messages)")
	def run_cli(menu_dir,verbose,quiet):
		"""Open the snippet menu at the cursor and copy the selected file.

		MENU_DIR defaults to the menu folder beside priblude.py on Windows
		and ./menu in the working directory on Linux.
		"""
		if verbose and quiet:
			raise click.UsageError("--verbose and --quiet options cannot be used together.")
		elif verbose: log_level=logging.DEBUG
		elif quiet: log_level=logging.ERROR
		else: log_level=logging.INFO
		logging.basicConfig(level=log_level, format='%(asctime)s %(levelname)s: %(message)s')
		logging.debug('Verbose mode is enabled.')
		
		if menu_dir is None:
			base = Path(__file__).resolve().parent if sys.platform == "win32" else Path.cwd()
			menu_dir = base / "menu"
		if not menu_dir.is_dir():
			raise click.ClickException(f"Menu directory not found: {menu_dir}")
		show_menu(menu_dir)

	run_cli()
