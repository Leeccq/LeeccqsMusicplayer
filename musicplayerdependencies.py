# ===== Imports nécessaires =====

import os
from textual.widgets import Static, ProgressBar

from tinytag import TinyTag
from io import BytesIO
from PIL import Image as pilimage


# Empêche pygame d'afficher son message dans le terminal
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


# ===== Gestion affichage boutons =====

def showplaytrackbutton(self):
	"""Affiche uniquement le bouton Play."""
	self.playtrackbutton.styles.display = "block"
	self.pausetrackbutton.styles.display = "none"
	self.stoptrackbutton.styles.display = "none"
	self.restarttrackbutton.styles.display = "none"


def showpausetrackbutton(self):
	"""Affiche uniquement le bouton Pause."""
	self.playtrackbutton.styles.display = "none"
	self.pausetrackbutton.styles.display = "block"
	self.stoptrackbutton.styles.display = "none"
	self.restarttrackbutton.styles.display = "none"


def showstoptrackbutton(self):
	"""Affiche uniquement le bouton Stop."""
	self.playtrackbutton.styles.display = "none"
	self.pausetrackbutton.styles.display = "none"
	self.stoptrackbutton.styles.display = "block"
	self.restarttrackbutton.styles.display = "none"


def showrestarttrackbutton(self):
	"""Affiche uniquement le bouton Restart."""
	self.playtrackbutton.styles.display = "none"
	self.pausetrackbutton.styles.display = "none"
	self.stoptrackbutton.styles.display = "none"
	self.restarttrackbutton.styles.display = "block"


# ===== Gestion du lecteur audio =====

def stopunloadmusic(self):
	"""Stop la musique et libère le fichier chargé."""
	if self.currentplayingmusicformat in ("mp3", "ogg", "wav", "flac", "mod", "xm", "it", "s3m", "mid", "midi"):
		pygame.mixer.music.stop()
		pygame.mixer.music.unload()


# ===== Gestion de la barre de progression =====

def progressbarmusicset(self):
	"""Initialise la barre de progression avec la durée totale du morceau."""

	progresstimemusic = self.query_one("#currentimemusicplayer", Static)
	progresstimemusic.update("00:00  ")

	totaltimemusic = self.query_one("#totaltimemusicplayer", Static)

	minutes, seconds = divmod(int(self.tag.duration), 60)
	totaltimemusic.update(f"  {minutes:02}:{seconds:02}")

	progressbarmusic = self.query_one("#progressbarsongmusic", ProgressBar)

	self.timepassedsong = 0
	progressbarmusic.update(total=self.tag.duration, progress=self.timepassedsong)


def updateprogressbarmusic(self):
	"""Met à jour la barre de progression pendant la lecture."""

	progressbarmusic = self.query_one("#progressbarsongmusic", ProgressBar)

	self.timepassedsong = float(pygame.mixer.music.get_pos()) / 1000.0
	progressbarmusic.update(progress=self.timepassedsong)

	minutes, seconds = divmod(int(self.timepassedsong), 60)

	progresstimemusic = self.query_one("#currentimemusicplayer", Static)
	progresstimemusic.update(f"{minutes:02}:{seconds:02}  ")


# ===== Gestion métadonnées musique =====

def setunknowmusicinfo(self):
	"""Affiche des informations par défaut si aucune métadonnée n'est disponible."""

	self.image.image = pilimage.open(self.image_path)

	self.titlemusic.update(self.currentplayingmusic)
	self.artistmusic.update("Unknown Artist")
	self.albummusic.update("Unknown Album")
	self.genremusic.update("Unknown Genre")
	self.yearmusic.update("Unknown Year")

	progressbarmusic = self.query_one("#progressbarsongmusic", ProgressBar)
	progressbarmusic.update(total=None, progress=None)

	progresstimemusic = self.query_one("#currentimemusicplayer", Static)
	progresstimemusic.update("--:--  ")

	totaltimemusic = self.query_one("#totaltimemusicplayer", Static)
	totaltimemusic.update("  --:--")


def imagetrack(self):
	"""Récupère l'image de la pochette depuis les métadonnées du fichier."""

	image_data = self.tag.get_image()

	if image_data:
		image = pilimage.open(BytesIO(image_data))
		return image

	return pilimage.open(self.image_path)


def setknownmusicinfo(self):
	"""Affiche les métadonnées du morceau."""

	self.image.image = imagetrack(self)

	self.titlemusic.update(self.tag.title if self.tag.title else self.currentplayingmusic)
	self.artistmusic.update(self.tag.artist if self.tag.artist else "Unknown Artist")
	self.albummusic.update(self.tag.album if self.tag.album else "Unknown Album")
	self.genremusic.update(self.tag.genre if self.tag.genre else "Unknown Genre")
	self.yearmusic.update(self.tag.year if self.tag.year else "Unknown Year")

	progressbarmusicset(self)


# ===== Chargement d'un nouveau morceau =====

def setnewtrackmusicplayer(self, pathmusic):

	self.currentplayingmusic = os.path.basename(pathmusic)

	stopunloadmusic(self)

	self.filepathmusic = self.app.selectedfilesfilebrowser[self.numbermusiccurrent]
	self.currentplayingmusicformat = self.currentplayingmusic.split(".", 1)[1]

	showplaytrackbutton(self)

	# Lecture des métadonnées si supporté
	if TinyTag.is_supported(self.filepathmusic):
		self.tag = TinyTag.get(self.filepathmusic, image=True)
		setknownmusicinfo(self)
	else:
		setunknowmusicinfo(self)

	self.updatelistmusictask.stop()


# ===== Contrôles lecture =====

def pausetrackmusic(self):

	if self.currentplayingmusicformat in ("mp3", "ogg", "wav", "flac", "mod", "xm", "it", "s3m", "mid", "midi"):
		pygame.mixer.music.pause()
		self.isplaying = True

	showplaytrackbutton(self)
	self.playtrackbutton.focus()


def playtrackmusic(self):

	if self.currentplayingmusic is not None:

		if self.currentplayingmusicformat in ("mp3", "ogg", "wav", "flac", "mod", "xm", "it", "s3m", "mid", "midi"):

			if self.isplaying:
				pygame.mixer.music.unpause()
			else:
				pygame.mixer.music.load(self.filepathmusic)
				pygame.mixer.music.play()

		self.pausetrackbutton.focus()


# ===== Navigation entre morceaux =====

def prevtrackmusic(self):

	if self.currentplayingmusic is not None:

		if self.numbermusiccurrent != 0:
			self.numbermusiccurrent -= 1

			if self.keeptracktask:
				self.keeptracktask.stop()
			self.isplaying = False

			setnewtrackmusicplayer(
				self,
				self.app.selectedfilesfilebrowser[self.numbermusiccurrent]
			)


def nexttrackmusic(self):

	if self.currentplayingmusic is not None:

		if len(self.app.selectedfilesfilebrowser) - 1 != self.numbermusiccurrent:
			self.numbermusiccurrent += 1

			if self.keeptracktask:
				self.keeptracktask.stop()
			self.isplaying = False

			setnewtrackmusicplayer(
				self,
				self.app.selectedfilesfilebrowser[self.numbermusiccurrent]
			)