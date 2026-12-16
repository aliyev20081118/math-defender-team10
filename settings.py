"""Configuration parameters, asset loaders, and audio synthesis for Math Board Defender."""

import math
import os
import random
import struct
import wave
import pygame

try:
    import cv2
except ImportError:
    cv2 = None

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".webp")
VIDEO_EXTENSIONS = (".mp4", ".avi", ".mov", ".webm", ".mkv", ".gif")
AUDIO_EXTENSIONS = (".mp3", ".wav", ".ogg", ".flac")

DIFFICULTY_PROFILES = {
    "easy": {
        "label": "Easy",
        "fall_speed": 1.05,
        "chaos_speed": 0.45,
        "points": 10,
        "coins": 2,
    },
    "medium": {
        "label": "Medium",
        "fall_speed": 1.35,
        "chaos_speed": 0.65,
        "points": 15,
        "coins": 3,
    },
    "hard": {
        "label": "Hard",
        "fall_speed": 1.75,
        "chaos_speed": 0.90,
        "points": 25,
        "coins": 5,
    },
}


def get_folder_files(folder_name: str, extensions: tuple[str, ...]) -> list[str]:
    """Find matching files inside assets/<folder_name>/ or <folder_name>/."""
    search_dirs = [
        os.path.join(BASE_DIR, "assets", folder_name),
        os.path.join(BASE_DIR, folder_name),
    ]
    found_files = []
    for folder in search_dirs:
        if os.path.isdir(folder):
            for fname in sorted(os.listdir(folder)):
                if fname.lower().endswith(extensions):
                    found_files.append(os.path.join(folder, fname))
            if found_files:
                break
    return found_files


def get_folder_images(folder_name: str) -> list[str]:
    """Return all image files in the specified asset folder."""
    return get_folder_files(folder_name, IMAGE_EXTENSIONS)


def find_background_video() -> str | None:
    """Search for a background video inside assets/bg/ or bg/."""
    videos = get_folder_files("bg", VIDEO_EXTENSIONS)
    return videos[0] if videos else None


def find_background_image() -> str | None:
    """Search for a chalkboard background image inside assets/bg/ or assets/."""
    images = get_folder_images("bg")
    if images:
        return images[0]
    for folder in (os.path.join(BASE_DIR, "assets"), BASE_DIR):
        if os.path.isdir(folder):
            for fname in sorted(os.listdir(folder)):
                if fname.lower().endswith(IMAGE_EXTENSIONS) and fname.lower().startswith(
                    ("bg", "background", "board", "chalkboard", "lovhe")
                ):
                    return os.path.join(folder, fname)
    return None


def load_clean_sprite(filepath: str, size: tuple[int, int]) -> pygame.Surface:
    """Load a sprite and strip dark/black backgrounds everywhere using corner-color sampling."""
    raw = pygame.image.load(filepath).convert_alpha()
    w, h = raw.get_size()

    corner_pixels = []
    for cx in (0, 1, w - 2, w - 1):
        for cy in (0, 1, h - 2, h - 1):
            if 0 <= cx < w and 0 <= cy < h:
                corner_pixels.append(raw.get_at((cx, cy)))

    if corner_pixels and all(c.a < 15 for c in corner_pixels):
        return pygame.transform.smoothscale(raw, size)

    max_dim = 220
    if w > max_dim or h > max_dim:
        ratio = max_dim / max(w, h)
        w = max(1, int(w * ratio))
        h = max(1, int(h * ratio))
        raw = pygame.transform.smoothscale(raw, (w, h))

    samples = []
    for cx in (0, 1, w - 2, w - 1):
        for cy in (0, 1, h - 2, h - 1):
            if 0 <= cx < w and 0 <= cy < h:
                samples.append(raw.get_at((cx, cy)))

    bg_r = sum(c.r for c in samples) / max(1, len(samples))
    bg_g = sum(c.g for c in samples) / max(1, len(samples))
    bg_b = sum(c.b for c in samples) / max(1, len(samples))
    bg_lum = max(bg_r, bg_g, bg_b)

    clean_surf = pygame.Surface((w, h), pygame.SRCALPHA)
    cut_dist = max(68.0, bg_lum + 48.0)
    feather_end = cut_dist + 42.0

    for y in range(h):
        for x in range(w):
            c = raw.get_at((x, y))
            dist = math.sqrt(
                (c.r - bg_r) ** 2 + (c.g - bg_g) ** 2 + (c.b - bg_b) ** 2
            )
            lum = max(c.r, c.g, c.b)

            if dist <= cut_dist or lum <= 52:
                clean_surf.set_at((x, y), (0, 0, 0, 0))
            elif dist < feather_end:
                factor = (dist - cut_dist) / (feather_end - cut_dist)
                alpha = int(c.a * factor)
                clean_surf.set_at((x, y), (c.r, c.g, c.b, alpha))
            else:
                clean_surf.set_at((x, y), (c.r, c.g, c.b, c.a))

    return pygame.transform.smoothscale(clean_surf, size)


class Settings:
    """Store all configuration settings for the game."""

    def __init__(self) -> None:
        """Initialize screen dimensions, chalkboard palette, shop prices, and speeds."""
        self.screen_width = 1200
        self.screen_height = 800
        self.bg_color = (26, 58, 42)
        self.grid_color = (34, 72, 53)
        self.dust_count = 45

        self.bg_image: pygame.Surface | None = None
        self.video_cap = None
        self.current_video_frame: pygame.Surface | None = None
        self._video_interval_ms = 33.3
        self._last_video_tick = 0

        self.base_holder_limit = 3
        self.turbo_multiplier = 2.0

        self.bomb_price = 200
        self.protect_price = 100
        self.protect_duration_ms = 20_000
        self.bomb_cooldown_ms = 15_000
        self.bomb_max_targets = 3

        self.chalks_allowed = 6
        self.speedup_scale = 1.07
        self.initialize_dynamic_settings("medium")

    def load_background(self) -> None:
        """Load the chalkboard background image or video."""
        video_path = find_background_video()
        if video_path and cv2 is not None:
            cap = cv2.VideoCapture(video_path)
            if cap.isOpened():
                self.video_cap = cap
                fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
                if fps <= 1 or fps > 60:
                    fps = 30.0
                self._video_interval_ms = 1000.0 / fps
                self.get_background_frame()
                return

        bg_path = find_background_image()
        if bg_path:
            raw_bg = pygame.image.load(bg_path).convert()
            self.bg_image = pygame.transform.smoothscale(
                raw_bg, (self.screen_width, self.screen_height)
            )

    def get_background_frame(self) -> pygame.Surface | None:
        """Return the next video frame or static chalkboard image."""
        if self.video_cap is None or cv2 is None:
            return self.bg_image

        now = pygame.time.get_ticks()
        if (
            self.current_video_frame is not None
            and (now - self._last_video_tick) < self._video_interval_ms
        ):
            return self.current_video_frame

        self._last_video_tick = now
        ret, frame = self.video_cap.read()
        if not ret:
            self.video_cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.video_cap.read()

        if ret:
            resized = cv2.resize(
                frame,
                (self.screen_width, self.screen_height),
                interpolation=cv2.INTER_LINEAR,
            )
            rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
            self.current_video_frame = pygame.image.frombuffer(
                rgb.tobytes(), (self.screen_width, self.screen_height), "RGB"
            ).convert()

        return self.current_video_frame

    def initialize_dynamic_settings(self, difficulty: str = "medium") -> None:
        """Reset dynamic movement speeds based on the selected difficulty level."""
        profile = DIFFICULTY_PROFILES.get(difficulty, DIFFICULTY_PROFILES["medium"])
        self.holder_speed_factor = 6.5
        self.chalk_speed_factor = 12.5
        self.target_fall_speed = profile["fall_speed"]
        self.target_chaos_speed = profile["chaos_speed"]

    def increase_speed(self) -> None:
        """Increase speeds gently as the player advances in levels."""
        self.holder_speed_factor *= self.speedup_scale
        self.chalk_speed_factor *= self.speedup_scale
        self.target_fall_speed *= self.speedup_scale
        self.target_chaos_speed *= self.speedup_scale

    def init_sounds(self) -> dict:
        """Create asset folders, synthesize default SFX, and load custom music from assets/music/."""
        assets_dir = os.path.join(BASE_DIR, "assets")
        music_dir = os.path.join(assets_dir, "music")
        target_dir = os.path.join(assets_dir, "target")
        digits_dir = os.path.join(assets_dir, "digits")
        chalk_dir = os.path.join(assets_dir, "chalk")
        holder_dir = os.path.join(assets_dir, "chalk_holder")
        bg_dir = os.path.join(assets_dir, "bg")

        for folder in (
            assets_dir,
            music_dir,
            target_dir,
            digits_dir,
            chalk_dir,
            holder_dir,
            bg_dir,
        ):
            os.makedirs(folder, exist_ok=True)

        sound_paths = {
            "throw": os.path.join(assets_dir, "throw.wav"),
            "hit": os.path.join(assets_dir, "hit.wav"),
            "level_up": os.path.join(assets_dir, "level_up.wav"),
            "game_over": os.path.join(assets_dir, "game_over.wav"),
            "bg_music": os.path.join(assets_dir, "bg_music.wav"),
        }
        self._generate_default_wavs(sound_paths)

        sounds = {}
        try:
            sounds["throw"] = pygame.mixer.Sound(sound_paths["throw"])
            sounds["throw"].set_volume(0.28)
            sounds["hit"] = pygame.mixer.Sound(sound_paths["hit"])
            sounds["hit"].set_volume(0.42)
            sounds["level_up"] = pygame.mixer.Sound(sound_paths["level_up"])
            sounds["level_up"].set_volume(0.48)
            sounds["game_over"] = pygame.mixer.Sound(sound_paths["game_over"])
            sounds["game_over"].set_volume(0.48)

            custom_tracks = get_folder_files("music", AUDIO_EXTENSIONS)
            bg_track = custom_tracks[0] if custom_tracks else sound_paths["bg_music"]

            pygame.mixer.music.load(bg_track)
            pygame.mixer.music.set_volume(0.25)
            pygame.mixer.music.play(-1)
        except pygame.error:
            pass
        return sounds

    def _generate_default_wavs(self, paths: dict) -> None:
        """Synthesize default WAV files if they do not exist."""
        sr = 44100
        if not os.path.exists(paths["throw"]):
            frames = [
                struct.pack(
                    "<h",
                    int(
                        14000
                        * (1 - i / (sr * 0.1))
                        * math.sin(2 * math.pi * (1100 - 750 * i / (sr * 0.1)) * (i / sr))
                    ),
                )
                for i in range(int(sr * 0.1))
            ]
            self._write_wav(paths["throw"], sr, b"".join(frames))
