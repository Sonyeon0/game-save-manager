import tkinter as tk
from tkinter import filedialog
from tkinter.messagebox import showerror, showwarning, showinfo, askyesno, askyesnocancel
import json
import shutil
import os
import subprocess
import platform
from datetime import datetime

saves = {
	"games" : [
  ]
}

def get_backups(game=None):
	if game == None:
		game = get_selected_game()
		if not game:
			return []
	backups = os.path.join("backups", game["name"])
	if not os.path.exists(backups):
   		return []
	return sorted(os.listdir(backups), reverse=True)

def delete_game():
	game = get_selected_game()
	if not game:
			showwarning(title="No game selected", message="Please select a game first")
			return
	confirmation = askyesno(title="Delete game?", message=f"'{game['name']}' will be removed from the list and all of its backups will be deleted. Continue?")
	if confirmation:
		pass
	else:
		return
	deletion_path = os.path.join("backups", game['name'])
	shutil.rmtree(deletion_path, ignore_errors=True)
	index = saves["games"].index(game)
	del saves["games"][index]
	create_json()
	refresh_game_list()

def refresh_game_list():
	games_list.delete(0, tk.END)
	for game in saves["games"]:
		games_list.insert(tk.END, game["name"])

def get_selected_game():
    selection = games_list.curselection()
    if not selection:
        return None
    return saves["games"][selection[0]]

def backup_save(game=None):
	if game is None:
		game = get_selected_game()
		if not game:
			showwarning(title="No game selected", message="Please select a game first")
			return
	source_path = game["path"]
	curgame = game["name"]
	curtime = datetime.now()
	formatted_time = curtime.strftime("%Y-%m-%d %H-%M-%S")
	destination_path = os.path.join("backups", curgame, formatted_time)
	shutil.copytree(source_path, destination_path, dirs_exist_ok=True)
	showinfo(title="Backup success", message=f"'{curgame}' save folder is backed up")

class BackupManageWindow():
	def __init__(self):
		self.game = get_selected_game()
		if not self.game:
			showwarning(title="No game selected", message="Please select a game first")
			return
		self.backups = get_backups(self.game)
		if self.backups == []:
			showwarning(title="No backups found", message="There are no backups of this game's files")
			return
		self.manage_window = tk.Toplevel()
		self.manage_window.title("Manage backups")
		self.manage_window.geometry("500x200+400+100")
		self.manage_window.attributes("-fullscreen", False, "-toolwindow", True)
		self.manage_window.grab_set()
		self.backup_list = tk.Listbox(self.manage_window, width=25)
		self.backup_list.place(anchor="nw", x=20)
		for backup in self.backups:
			self.backup_list.insert(tk.END, backup)
		seldelete_btn = tk.Button(self.manage_window, text="Delete selected", command=self.delete_selected, width=15)
		seldelete_btn.place(x=300, y=20)
		alldelete_btn = tk.Button(self.manage_window, text="Delete all", command=self.delete_all, width=15)
		alldelete_btn.place(x=300, y=70)
		open_btn = tk.Button(self.manage_window, text= "Open folder", command=self.open_folder, width=15)
		open_btn.place(x=300, y=120)

	def get_selected_save(self):
		selection = self.backup_list.curselection()
		if not selection:
			return None
		return self.backup_list.get([selection[0]])

	def open_folder(self):
		save_backup = self.get_selected_save()
		if not save_backup:
			showwarning(title="No save selected", message="Please select a backup first")
			return
		path = os.path.join("backups", self.game["name"], save_backup)
		if not os.path.exists(path):
			showerror("Error", "Backup folder does not exist")
			return
		if platform.system() == "Windows":
			os.startfile(path)
		elif platform.system() == "Darwin":
			subprocess.Popen(["open", path])
		else:
			subprocess.Popen(["xdg-open", path])

	def delete_selected(self):
		save_backup = self.get_selected_save()
		if not save_backup:
			showwarning(title="No save selected", message="Please select a backup first")
			return
		deletion_path = os.path.join("backups", self.game["name"], save_backup)
		confirmation = askyesno(title="Delete backup files?", message="This backup will be permanently deleted. Continue?")
		if confirmation:
			pass
		else:
			return
		shutil.rmtree(deletion_path, ignore_errors=True)
		self.backups = get_backups(self.game)
		self.backup_list.delete(0, tk.END)
		for backup in self.backups:
			self.backup_list.insert(tk.END, backup)
		showinfo(title="Deletion Successful", message="Backup successfully deleted")

	def delete_all(self):
		deletion_path = os.path.join("backups", self.game["name"])
		confirmation = askyesno(title="Delete backup files?", message=f"All backups of '{self.game['name']}' saves will be permanently deleted. Continue?")
		if confirmation:
			pass
		else:
			return
		shutil.rmtree(deletion_path, ignore_errors=True)
		showinfo(title="Deletion Successful", message="Backups successfully deleted")
		self.manage_window.destroy()

class GameRecoverWindow():
	def __init__(self):
		self.game = get_selected_game()
		if not self.game:
			showwarning(title="No game selected", message="Please select a game first")
			return
		backups = get_backups(self.game)
		if backups == []:
			showwarning(title="No backups found", message="There are no backups of this game's files")
			return
		self.recover_window = tk.Toplevel()
		self.recover_window.title("Choose the backup")
		self.recover_window.geometry("500x200+400+100")
		self.recover_window.attributes("-fullscreen", False, "-toolwindow", True)
		self.recover_window.grab_set()
		self.backup_list = tk.Listbox(self.recover_window, width=25)
		self.backup_list.pack(anchor="nw", padx=3)
		for backup in backups:
			self.backup_list.insert(tk.END, backup)
		select_btn = tk.Button(self.recover_window, text="Select", command=self.recover_save)
		select_btn.pack(anchor="se")

	def get_selected_save(self):
		selection = self.backup_list.curselection()
		if not selection:
			return None
		return self.backup_list.get([selection[0]])

	def recover_save(self):
		save_backup = self.get_selected_save()
		if not save_backup:
			showwarning(title="No save selected", message="Please select a backup first")
			return
		source_path = os.path.join("backups", self.game["name"], save_backup)
		destination_path = self.game["path"]
		if os.path.exists(destination_path):
			confirmation = askyesnocancel(title="Backup current files?", message="Your current save files will be overwritten. Make a backup of them?")
			if confirmation == None:
				return
			elif not confirmation:
				pass
			elif confirmation:
				backup_save(self.game)
		shutil.copytree(source_path, destination_path, dirs_exist_ok=True)
		showinfo(title="Recover Successful", message=f"'{self.game['name']}' save files successfully recovered")
		self.recover_window.destroy()

def create_json():
	with open("saves.json", "w") as f:
		json.dump(saves, f, indent=2)

def read_json():
	with open("saves.json", "r") as f:
		return json.load(f)

class GameNameWindow():
	def __init__(self):
		self.path = filedialog.askdirectory(title="Save directory")
		if not self.path:
			return
		self.name_window = tk.Toplevel()
		self.name_window.title("Game name: ")
		self.name_window.geometry("300x80+450+200")
		self.name_window.attributes("-fullscreen", False, "-toolwindow", True)
		self.name_window.grab_set()
		self.game_name = tk.Entry(self.name_window, width="200")
		self.game_name.pack(pady="10")
		save_name = tk.Button(self.name_window, text="Save", command=self.save_game_name)
		save_name.pack(anchor="se", padx="5")

	def save_game_name(self):
		games_name = self.game_name.get().strip()
		if not games_name:
			return
		for game in saves["games"]:
			if game["name"] == games_name:
				showerror(title="Duplicate error", message="This game is in the list already")
				return
		self.name_window.destroy()
		saves["games"].append({
			"name": games_name,
			"path": self.path
			})
		create_json()
		refresh_game_list()

def open_manage_backups():
	BackupManageWindow()

def open_add_game():
	GameNameWindow()

def open_recover():
	GameRecoverWindow()

if not os.path.exists("saves.json"):
	create_json()
elif os.path.getsize("saves.json") == 0:
	create_json()
else:
	saves = read_json()

root = tk.Tk()
root.title("Game Save Manager")
root.geometry("500x400+400+100")

games_list = tk.Listbox(width=40)
games_list.place(anchor="nw", y="10")
refresh_game_list()

add_btn = tk.Button(text="Add a game", command=open_add_game, width=15, height=2)
add_btn.place(x=300, y=20, fill=None)

backup_btn = tk.Button(text="Backup", command=backup_save, width=15, height=2)
backup_btn.place(x=300, y=70, fill=None)

recover_btn = tk.Button(text="Recover", command=open_recover, width=15, height=2)
recover_btn.place(x=300, y=120, fill=None)

manage_btn = tk.Button(text="Manage backups", command=open_manage_backups, width=15, height=2)
manage_btn.place(x=300, y=170, fill=None)

gamdelete_button = tk.Button(text="Delete game", command=delete_game, width=15, height=2)
gamdelete_button.place(x=300, y=220, fill=None)

root.mainloop()