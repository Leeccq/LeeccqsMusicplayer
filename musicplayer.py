# ===== Imports nécessaires =====

import os

from textual.app import App, ComposeResult
from textual.widgets import Static, Button, ProgressBar
from textual.containers import Container, HorizontalGroup, VerticalGroup


from tinytag import TinyTag
from PIL import Image as pilimage
from textual_image.widget import Image

from filebrowser import filebrowser
import musicplayerdependencies


# Empêche le message de bienvenue de pygame
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class MusicPlayerApp(App):

	CSS_PATH = "musicplayer.tcss"

	def compose(self) -> ComposeResult:
		"""Construction de l'interface."""

		pygame.mixer.init()

		# ===== Variables internes du lecteur =====
		self.image = Image()
		self.currentplayingmusic = None
		self.track = None
		self.isplaying = False
		self.currentplayingmusicformat = None
		self.prevselectedfiles = None
		self.numbermusiccurrent = 0
		self.keeptracktask = False

		# Liste des fichiers sélectionnés dans le filebrowser
		self.app.selectedfilesfilebrowser = None

		yield Button("Select in Filebrowser", id="showfilebrowsermusicplayerbutton")

		# ===== Image par défaut (template) =====
		self.script_dir = os.path.dirname(os.path.abspath(__file__))
		self.image_path = os.path.join(self.script_dir, "template.png")

		self.image.image = pilimage.open(self.image_path)

		yield Container(
			self.image,
			id="containerimage"
		)

		# ===== Boutons du lecteur =====
		self.playtrackbutton = Button("▶", id="playtrackbuttonmusic")
		self.pausetrackbutton = Button("||", id="pausetrackbuttonmusic")
		self.stoptrackbutton = Button("■", id="stoptrackbuttonmusic")
		self.restarttrackbutton = Button("↻", id="restarttrackbuttonmusic")

		# ===== Informations sur la musique =====
		self.titlemusic = Static("Unknown Title", classes="infomusictag")
		self.artistmusic = Static("Unknown Artist", classes="infomusictag")
		self.albummusic = Static("Unknown Album", classes="infomusictag")
		self.genremusic = Static("Unknown Genre", classes="infomusictag")
		self.yearmusic = Static("Unknown Year", classes="infomusictag")

		# ===== Interface principale =====
		yield VerticalGroup(

			# Barre de progression
			HorizontalGroup(
				Static("--:--  ", id="currentimemusicplayer"),
				ProgressBar(total=None, show_eta=False, show_percentage=False, id="progressbarsongmusic"),
				Static("  --:--", id="totaltimemusicplayer"),
				id="horizonprogressbarmusic",
			),

			# Boutons de contrôle
			HorizontalGroup(
				Button("|◀", id="prevtrackbuttonmusic"),
				self.playtrackbutton,
				self.pausetrackbutton,
				self.stoptrackbutton,
				Button("▶|", id="nexttrackbuttonmusic"),
				id="horizonmusicplaybuttons",
			),

			# Informations sur la musique
			VerticalGroup(
				self.titlemusic,
				self.artistmusic,
				self.albummusic,
				self.genremusic,
				self.yearmusic,
				id="infomusictagverti",
			),

			id="vertimusic",
		)

		# Affiche uniquement le bouton play au démarrage
		musicplayerdependencies.showplaytrackbutton(self)

	# ===== Mise à jour du lecteur =====
	def keeptrackandupdate(self) -> None:
		"""Met à jour la barre de progression et passe au morceau suivant."""

		if pygame.mixer.music.get_busy():
			musicplayerdependencies.updateprogressbarmusic(self)

		else:
			# Vérifie si la musique est réellement terminée
			if abs(self.timepassedsong - self.tag.duration) < 0.5:

				self.keeptracktask.stop()

				if len(self.app.selectedfilesfilebrowser) - 1 != self.numbermusiccurrent:

					musicplayerdependencies.nexttrackmusic(self)
					musicplayerdependencies.playtrackmusic(self)

					self.keeptracktask = self.set_interval(
						1 / 24, self.keeptrackandupdate
					)

					musicplayerdependencies.showpausetrackbutton(self)

				else:
					musicplayerdependencies.showplaytrackbutton(self)
					self.playtrackbutton.focus()

	# ===== Gestion des boutons =====
	def on_button_pressed(self, event: Button.Pressed) -> None:


		if event.button.id == "showfilebrowsermusicplayerbutton":

			# Sauvegarde la sélection précédente
			self.prevselectedfiles = list(self.app.selectedfilesfilebrowser or [])

			filebrowser.callfilebrowser(self, "/", True)

			# Vérifie régulièrement si une sélection a changé
			self.updatelistmusictask = self.set_interval(
				1 / 24, self.updatelistmusic
			)

		if event.button.id == "nexttrackbuttonmusic":

			if pygame.mixer.music.get_busy():

				musicplayerdependencies.pausetrackmusic(self)
				musicplayerdependencies.nexttrackmusic(self)
				musicplayerdependencies.playtrackmusic(self)

				self.keeptracktask = self.set_interval(
					1 / 24, self.keeptrackandupdate
				)

				musicplayerdependencies.showpausetrackbutton(self)

			else:
				musicplayerdependencies.nexttrackmusic(self)

		if event.button.id == "prevtrackbuttonmusic":
			musicplayerdependencies.prevtrackmusic(self)

		if event.button.id == "playtrackbuttonmusic":

			if self.currentplayingmusic is not None:

				musicplayerdependencies.playtrackmusic(self)

				self.keeptracktask = self.set_interval(
					1 / 24, self.keeptrackandupdate
				)

				musicplayerdependencies.showpausetrackbutton(self)

		if event.button.id == "pausetrackbuttonmusic":
			musicplayerdependencies.pausetrackmusic(self)

	# ===== Mise à jour après sélection dans le filebrowser =====
	def updatelistmusic(self) -> None:

		if self.prevselectedfiles != self.app.selectedfilesfilebrowser:

			if self.app.selectedfilesfilebrowser:

				if self.keeptracktask:
					self.keeptracktask.stop()

				self.numbermusiccurrent = 0

				musicplayerdependencies.setnewtrackmusicplayer(
					self,
					self.app.selectedfilesfilebrowser[self.numbermusiccurrent]
				)

				self.isplaying = False


# ===== Lancement de l'application =====
if __name__ == "__main__":
	app = MusicPlayerApp()
	app.run()