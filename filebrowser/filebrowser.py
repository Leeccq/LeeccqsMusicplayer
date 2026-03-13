# ===== Imports nécessaires =====

import os

from textual.app import ComposeResult
from textual.widgets import Button, Input
from textual.containers import Container, HorizontalGroup, VerticalScroll
from textual.screen import ModalScreen


class FileBrowser(ModalScreen):

	CSS_PATH = "filebrowser.tcss"

	def compose(self) -> ComposeResult:
		"""Construit l'interface du navigateur de fichiers."""

		self.numberitem = 0

		with Container(id="filebrowsermainwindow"):

			# ===== Champ pour saisir un chemin =====
			with HorizontalGroup(id="filepathgroup"):
				yield Input(
					value=self.app.startfilepath,
					placeholder="Insert a File Path",
					id="filepathinput"
				)

			# ===== Liste des fichiers et dossiers =====
			with VerticalScroll(id="allfoldersfiles"):

				self.files_and_folders = os.listdir(self.app.startfilepath)

				# bouton pour remonter d'un dossier
				if self.app.startfilepath != "/":
					yield Button("../", id="backfolder")

				for item in self.files_and_folders:

					item_path = os.path.join(self.app.startfilepath, item)
					self.numberitem += 1

					if os.path.isdir(item_path):
						yield Button(
							f" > {item}",
							classes="foldersfilebrowser",
							id=f"folder_{self.numberitem}"
						)

					elif os.path.isfile(item_path):
						yield Button(
							item,
							classes="filesfilebrowser",
							id=f"file_{self.numberitem}"
						)

			# ===== Boutons confirmer / annuler =====
			with HorizontalGroup(id="confirmcancelfilebrowser"):
				yield Button("Confirm", id="confirmfilebrowser")
				yield Button("Cancel", id="cancelfilebrowser")

	# ===== Gestion des boutons =====
	def on_button_pressed(self, event: Button.Pressed) -> None:
		# Annulation
		if event.button.id == "cancelfilebrowser":
			self.app.pop_screen()

		# ===== Sélection d'un fichier =====
		elif event.button.id.startswith("file_"):

			if not self.app.canfolderselectfilebrowser:

				buttons = self.query(Button)

				for button in buttons:
					if button.has_class("file_selected"):

						# désélection si on reclique
						if event.button == button:
							button.remove_class("file_selected")
							return

						elif not self.app.canmultipleselectfilebrowser:
							button.remove_class("file_selected")

				event.button.add_class("file_selected")

		# ===== Sélection ou ouverture d'un dossier =====
		elif event.button.id.startswith("folder_"):

			folder = str(event.button.label).lstrip(" > ")

			if self.app.canfolderselectfilebrowser:

				buttons = self.query(Button)

				for button in buttons:

					if button.has_class("folder_selected"):

						# ouverture du dossier sélectionné
						if event.button == button:

							self.app.startfilepath += f"{folder}/"

							self.app.pop_screen()
							self.app.push_screen(FileBrowser())
							return

						elif not self.app.canmultipleselectfilebrowser:
							button.remove_class("file_selected")
							button.remove_class("folder_selected")

				event.button.add_class("folder_selected")

			else:
				# navigation dans le dossier
				self.app.startfilepath += f"{folder}/"

				self.app.pop_screen()
				self.app.push_screen(FileBrowser())

		# ===== Retour dossier parent =====
		elif event.button.id == "backfolder":

			self.app.startfilepath = (
				"/".join(
					self.app.startfilepath.rstrip("/").rsplit("/", 1)[:-1]
				) + "/"
			)

			self.app.pop_screen()
			self.app.push_screen(FileBrowser())

		# ===== Confirmation sélection =====
		elif event.button.id == "confirmfilebrowser":

			fileslist = []
			folderlist = []

			buttons = self.query(Button)

			for button in buttons:

				if button.has_class("file_selected"):
					fileslist.append(f"{self.app.startfilepath}{button.label}")

				if button.has_class("folder_selected"):
					folderlist.append(f"{self.app.startfilepath}{button.label}")

			if fileslist or folderlist:

				self.app.pop_screen()

				self.app.selectedfilesfilebrowser = fileslist
				self.app.selectedfolderfilebrowser = folderlist


	# ===== Modification du chemin dans le champ input =====
	def on_input_changed(self, event: Input.Changed) -> None:
		if event.input.id == "filepathinput":

			if event.input.value != self.app.startfilepath:

				# recharge le navigateur si chemin valide
				if event.input.value.endswith("/"):

					if os.path.exists(event.input.value):

						self.app.startfilepath = event.input.value

						self.app.pop_screen()
						self.app.push_screen(FileBrowser())


def callfilebrowser(self,startpath,multiple):
	self.app.startfilepath = startpath
	self.app.canmultipleselectfilebrowser = multiple
	self.app.canfolderselectfilebrowser = False
	self.app.push_screen(FileBrowser())