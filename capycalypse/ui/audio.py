# capycalypse/ui/audio.py
import pygame

from capycalypse.ui.assets import ASSETS_DIR

# Message de world.events -> fichier dans assets/sounds/
SOUNDS = {
    "coin": "coin.wav",
    "powerup": "powerup.wav",
    "hit": "hit.wav",
}
MUSIC = "music.ogg"                                          # Fichier dans assets/music/

SOUND_VOLUME = 0.5                                           # Volumes entre 0 et 1
MUSIC_VOLUME = 0.35                                          # Musique plus basse, pour bien entendre les sons


class Audio:
    """Musique de fond et effets sonores du jeu (T36)."""

    def __init__(self):
        self.muted = False                                   # True quand le son est coupé (touche M)
        self.sounds = {}                                     # Nom du message -> son chargé
        try:
            pygame.mixer.init()
        except pygame.error:                                 # Pas de carte son : le jeu marche quand même, sans son
            self.enabled = False
            return
        self.enabled = True

        pygame.mixer.set_num_channels(16)                    # 8 par défaut : trop peu quand on ramasse plein de pièces
        for name, filename in SOUNDS.items():
            self.sounds[name] = pygame.mixer.Sound(ASSETS_DIR / "sounds" / filename)
            self.sounds[name].set_volume(SOUND_VOLUME)

    def play(self, name):
        """Joue le son d'un message de world.events. Un message sans son est ignoré."""
        if self.muted or name not in self.sounds:
            return
        self.sounds[name].play()

    def play_music(self):
        """Lance la musique en boucle."""
        if not self.enabled:
            return
        pygame.mixer.music.load(ASSETS_DIR / "music" / MUSIC)
        pygame.mixer.music.set_volume(MUSIC_VOLUME)
        pygame.mixer.music.play(-1)                          # -1 = recommence sans fin
        if self.muted:
            pygame.mixer.music.pause()

    def toggle_mute(self):
        """Coupe ou remet tout le son (touche M)."""
        self.muted = not self.muted
        if not self.enabled:
            return
        if self.muted:
            pygame.mixer.music.pause()                       # La musique reprendra au même endroit
            pygame.mixer.stop()                              # Arrête aussi les sons en cours
        else:
            pygame.mixer.music.unpause()
