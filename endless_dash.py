import pygame
import random
import os 

# --- Initialization ---
pygame.init()
pygame.mixer.init() # Initialize the mixer for audio

# --- Constants ---
SCREEN_WIDTH = 800 
SCREEN_HEIGHT = 600 
GROUND_HEIGHT = 500 
FPS = 60
WHITE = (255, 255, 255) 
BLACK = (0, 0, 0)
GREEN = (50, 200, 50)
RED = (200, 50, 50)
DARK_GREY = (50, 50, 50)
LIGHT_GREY = (80, 80, 80)
ACCENT_BLUE = (0, 150, 255) # Used for Speed Boost fallback
GOLD = (255, 215, 0) # Used for Invincibility fallback
BRIGHT_RED = (255, 50, 50) 
BRIGHT_GREEN = (0, 255, 0) # Used for Score Multiplier fallback

# --- User Input Keys ---
JUMP_KEY = pygame.K_SPACE
CROUCH_KEY = pygame.K_DOWN # Key to duck/crouch

# --- Audio Paths ---
MENU_MUSIC_PATH = 'music/menu_theme.mp3'
CHAR_SELECT_MUSIC_PATH = 'music/character_select_theme.mp3'
GAME_MUSIC_PATHS = ['music/track_a.mp3', 'music/track_b.mp3', 'music/track_c.mp3']
GAME_OVER_SOUND_PATH = 'sound/game_over_buzzer.mp3' 

# --- Button and UI Paths ---
START_BUTTON_PATH = 'start_button.png' 
CHARACTERS_BUTTON_PATH = 'characters_button.png'
CHAR_SELECT_BACKGROUND_IMAGE_PATH = 'character_select_background.jpg' 

# --- Static Background Paths (These will NOT change with character selection) ---
STATIC_MENU_BG_PATH = 'menu_background.jpg' 
STATIC_GAME_OVER_BG_PATH = 'game_over_background.jpg'

# --- Themed Character Asset Definitions ---
THEME_DATA = {
    "Jerry": {
        "run": "jerry_run.png",
        "jump": "jerry_jump.png",
        "idle": "jerry_idle.png", 
        "crouch": "jerry_crouch.png",
        "game_bg_path": 'game_background.png',
        "obstacle_paths": ['obstacle_1.png', 'obstacle_2.png', 'obstacle_3.png'], # Ground obstacles
        "flying_obstacle_paths": ['bird.png'], # Air obstacles <-- UPDATED
        "collectible_path": "cheese.png"
    },
    "Tom": {
        "run": "tom_run.png",
        "jump": "tom_jump.png",
        "idle": "tom_idle.png",
        "crouch": "tom_crouch.png",
        "game_bg_path": 'tom_game_bg.png', 
        "obstacle_paths": ['tom_obstacle_a.png', 'tom_obstacle_b.png', 'tom_obstacle_c.png'],
        "flying_obstacle_paths": ['bird.png'], # Air obstacles <-- UPDATED
        "collectible_path": "fish.png"
    },
    "Spike": {
        "run": "spike_run.png",
        "jump": "spike_jump.png",
        "idle": "spike_idle.png",
        "crouch": "spike_crouch.png",
        "game_bg_path": 'spike_game_bg.png', 
        "obstacle_paths": ['spike_rock.png', 'spike_bush.png', 'spike_log.png'],
        "flying_obstacle_paths": ['bird.png'], # Air obstacles <-- UPDATED
        "collectible_path": "bones.png"
    },
    "Butch": {
        "run": "butch_run.png",
        "jump": "butch_jump.png",
        "idle": "butch_idle.png",
        "crouch": "butch_crouch.png",
        "game_bg_path": 'butch_bg.png', 
        "obstacle_paths": ['tom_obstacle_a.png', 'tom_obstacle_b.png', 'tom_obstacle_c.png'],
        "flying_obstacle_paths": ['bird.png'], # Air obstacles <-- UPDATED
        "collectible_path": "fish.png"
    },
    "Tyke": {
        "run": "tyke_run.png",
        "jump": "tyke_jump.png",
        "idle": "tyke_idle.png",
        "crouch": "tyke_run.png",
        "game_bg_path": 'tyke_bg.png',
        "obstacle_paths": ['spike_rock.png', 'spike_bush.png', 'spike_log.png'],
        "flying_obstacle_paths": ['bird.png'], # Air obstacles <-- UPDATED
        "collectible_path": "bones.png"
    }
}
DEFAULT_CHARACTER = list(THEME_DATA.keys())[0]

# --- Power-Up Asset Paths ---
POWERUP_PATHS = {
    "SpeedBoost": "lightning.png",
    "Invincibility": "milk.png",
    "ScoreMultiplier": "x2.png", 
}


# --- Asset Dimensions and Static Paths ---
SPRITE_WIDTH = 100          # Player base width
SPRITE_HEIGHT = 100         # Player base height
CROUCH_HEIGHT = 50          # Player height when crouching
OBSTACLE_BASE_SIZE = 120    # Obstacle base width/height (120x120)
FLYING_OBSTACLE_HEIGHT = 60 # Height of the flying obstacle visual
FLYING_OBSTACLE_Y = GROUND_HEIGHT - SPRITE_HEIGHT - 50 # Y position for flying obstacles
MAX_OBSTACLE_SCALE = 1.25   
CHAR_SELECT_WIDTH = 200
CHAR_SELECT_HEIGHT = 200

# Power Up Constants
POWERUP_SIZE = 40
POWER_UP_TYPES = ["SpeedBoost", "Invincibility", "ScoreMultiplier"]
INVINCIBILITY_DURATION = 5000 
MULTIPLIER_DURATION = 8000     
SPEED_BOOST_DURATION = 3000    # *** MODIFIED: Reduced to 3 seconds
TEMP_SCORE_MULTIPLIER = 2      # *** MODIFIED: Reduced for the slowdown effect

# Scoring
COLLECTIBLE_SCORE = 50
BASE_SCORE_TICK = 1 

# --- Game Variables ---
game_active = False 
score = 0
high_score = 0
total_jumps_lifetime = 0 
unlocked_characters = {"Jerry"} 
game_speed = 7.0   
INITIAL_GAME_SPEED = 7.0   
MAX_SPEED = 30.0
menu_screen = 'main' 
current_character = DEFAULT_CHARACTER 
current_music_state = None 
current_environment_state = 'GROUND' # Only 'GROUND' or 'AIR' now. Removed 'GAP'.

# Power-Up Variables
is_invincible = False
invincibility_timer = 0
score_multiplier = 1 
multiplier_timer = 0
speed_boost_active = False
speed_boost_timer = 0
saved_speed = INITIAL_GAME_SPEED # *** NEW GLOBAL VARIABLE: Saves speed before dampener activates

# Level Up Display Variables
level_up_display_time = 0 
LEVEL_UP_DURATION = 1000 
LEVEL_UP_ALPHA = 150     

# Character Select Screen Variables 
selected_char_index = 0 
character_names = list(THEME_DATA.keys()) 

# Difficulty Constants
SCORE_LEVEL_UP = 500   
SPEED_INCREMENT = 3.0
MIN_SPAWN_DELAY_MS = 300
INITIAL_SPAWN_DELAY_MS = 1500 

# Environment Constants
ENVIRONMENT_CHECK = pygame.USEREVENT + 4
ENVIRONMENT_CHANGE_INTERVAL = 3000 

# Character Unlock Constants 
UNLOCK_CONDITIONS = {
    "Tom": {"type": "score", "threshold": 1000},
    "Spike": {"type": "jumps", "threshold": 500},
    "Butch": {"type": "score", "threshold": 2000},
    "Tyke": {"type": "jumps", "threshold": 250}
}

# --- Setup Screen, Clock, and Font (Unchanged) ---
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Themed Endless Dash Pygame")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36) 
large_font = pygame.font.Font(None, 80) 

# --- Audio Loading (Uses imported path) ---
GAME_OVER_BUZZER = None 
try:
    GAME_OVER_BUZZER = pygame.mixer.Sound(GAME_OVER_SOUND_PATH)
except pygame.error:
    print(f"Warning: Could not load sound file {GAME_OVER_SOUND_PATH}. Sound effects disabled.")


def create_fallback_sprite(color, width, height):
    """Creates a simple colored square as a default visual."""
    surf = pygame.Surface([width, height], pygame.SRCALPHA)
    surf.fill(color)
    return surf

# --- Asset Management Functions ---

# Global variables for currently loaded theme assets
RAW_OBSTACLE_ASSETS = []
RAW_FLYING_OBSTACLE_ASSETS = [] # for high obstacles
player_assets = {}
menu_background_asset = None
game_background_asset = None
game_over_background_asset = None
char_select_background_asset = None 
ALL_CHARACTER_ASSETS = {}
start_button_asset = None
characters_button_asset = None
collectible_asset = None 
powerup_assets = {}    

def load_all_static_assets():
    """
    Loads static assets like buttons, all character sprites, fixed backgrounds,
    and generic power-up assets.
    """
    global ALL_CHARACTER_ASSETS, start_button_asset, characters_button_asset, char_select_background_asset
    global menu_background_asset, game_over_background_asset, powerup_assets
    
    # 1. Load ALL Character Sprites (run/jump/idle/crouch)
    for name, paths in THEME_DATA.items():
        ALL_CHARACTER_ASSETS[name] = {}
        for key, path in paths.items():
            if key in ['run', 'jump', 'idle', 'crouch']:
                try:
                    # Special handling for Tyke: If crouch uses run asset path, it will still load 
                    # the run image but be scaled down, achieving the desired effect.
                    if os.path.exists(path):
                        original_image = pygame.image.load(path).convert_alpha()
                        
                        if key == 'idle':
                            scaled_image = pygame.transform.scale(original_image, (CHAR_SELECT_WIDTH, CHAR_SELECT_HEIGHT))
                        elif key == 'crouch': # Scale crouch image to the fixed crouch size (100x50)
                            scaled_image = pygame.transform.scale(original_image, (SPRITE_WIDTH, CROUCH_HEIGHT))
                        else:
                            # Player assets use SPRITE_WIDTH/HEIGHT (100x100)
                            scaled_image = pygame.transform.scale(original_image, (SPRITE_WIDTH, SPRITE_HEIGHT))
                            
                        ALL_CHARACTER_ASSETS[name][key] = scaled_image
                    else:
                        # Fallback logic for missing files
                        if key == 'idle':
                            fallback_size = (CHAR_SELECT_WIDTH, CHAR_SELECT_HEIGHT)
                            color = GREEN
                        elif key == 'crouch':
                            fallback_size = (SPRITE_WIDTH, CROUCH_HEIGHT)
                            color = RED
                        else:
                            fallback_size = (SPRITE_WIDTH, SPRITE_HEIGHT)
                            color = GREEN
                        ALL_CHARACTER_ASSETS[name][key] = create_fallback_sprite(color, fallback_size[0], fallback_size[1])
                except pygame.error:
                    # Fallback logic for loading errors
                    if key == 'idle':
                        fallback_size = (CHAR_SELECT_WIDTH, CHAR_SELECT_HEIGHT)
                        color = GREEN
                    elif key == 'crouch':
                        fallback_size = (SPRITE_WIDTH, CROUCH_HEIGHT)
                        color = RED
                    else:
                        fallback_size = (SPRITE_WIDTH, SPRITE_HEIGHT)
                        color = GREEN
                    ALL_CHARACTER_ASSETS[name][key] = create_fallback_sprite(color, fallback_size[0], fallback_size[1])

    # 2. Load Generic Power-Up Assets 
    powerup_assets = {}
    powerup_fallbacks = {
        "SpeedBoost": ACCENT_BLUE,
        "Invincibility": GOLD,
        "ScoreMultiplier": BRIGHT_GREEN
    }

    for pu_type in POWER_UP_TYPES:
        path = POWERUP_PATHS.get(pu_type) 
        fallback_color = powerup_fallbacks[pu_type]
        asset_loaded = False
        if path:
            try:
                if os.path.exists(path):
                    original_image = pygame.image.load(path).convert_alpha()
                    scaled_image = pygame.transform.scale(original_image, (POWERUP_SIZE, POWERUP_SIZE))
                    powerup_assets[pu_type] = scaled_image
                    asset_loaded = True
                else:
                    print(f"Warning: PowerUp image not found at: {path}. Using fallback color.")
            except pygame.error:
                print(f"Error loading image: {path}. Using fallback color.")
        
        if not asset_loaded:
            powerup_assets[pu_type] = create_fallback_sprite(fallback_color, POWERUP_SIZE, POWERUP_SIZE)

    # 3. Load Buttons and Select Background (Static) 
    BUTTON_SIZE = 150
    BUTTON_DIMENSIONS = (BUTTON_SIZE, BUTTON_SIZE) 
    
    try:
        if os.path.exists(START_BUTTON_PATH):
            original_image = pygame.image.load(START_BUTTON_PATH).convert_alpha()
            start_button_asset = pygame.transform.scale(original_image, BUTTON_DIMENSIONS)
    except pygame.error:
        start_button_asset = create_fallback_sprite(GOLD, BUTTON_DIMENSIONS[0], BUTTON_DIMENSIONS[1])
        
    try:
        if os.path.exists(CHARACTERS_BUTTON_PATH):
            original_image = pygame.image.load(CHARACTERS_BUTTON_PATH).convert_alpha()
            characters_button_asset = pygame.transform.scale(original_image, BUTTON_DIMENSIONS)
    except pygame.error:
        characters_button_asset = create_fallback_sprite(ACCENT_BLUE, BUTTON_DIMENSIONS[0], BUTTON_DIMENSIONS[1])

    try:
        if os.path.exists(CHAR_SELECT_BACKGROUND_IMAGE_PATH):
            original_image = pygame.image.load(CHAR_SELECT_BACKGROUND_IMAGE_PATH).convert()
            char_select_background_asset = pygame.transform.scale(original_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
        else:
            char_select_background_asset = create_fallback_sprite(DARK_GREY, SCREEN_WIDTH, SCREEN_HEIGHT) 
    except pygame.error:
        char_select_background_asset = create_fallback_sprite(DARK_GREY, SCREEN_WIDTH, SCREEN_HEIGHT) 
    
    # 4. Load Static Backgrounds (Menu and Game Over) 
    try:
        if os.path.exists(STATIC_MENU_BG_PATH):
            original_image = pygame.image.load(STATIC_MENU_BG_PATH).convert()
            menu_background_asset = pygame.transform.scale(original_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
    except pygame.error:
        menu_background_asset = create_fallback_sprite(BLACK, SCREEN_WIDTH, SCREEN_HEIGHT)

    try:
        if os.path.exists(STATIC_GAME_OVER_BG_PATH):
            original_image = pygame.image.load(STATIC_GAME_OVER_BG_PATH).convert()
            game_over_background_asset = pygame.transform.scale(original_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
    except pygame.error:
        game_over_background_asset = create_fallback_sprite(BLACK, SCREEN_WIDTH, SCREEN_HEIGHT)
    

def load_current_theme_assets(character_name):
    """
    Loads all theme-specific dynamic assets: player assets, game backgrounds, 
    obstacles, collectibles, and flying obstacles.
    """
    global RAW_OBSTACLE_ASSETS, RAW_FLYING_OBSTACLE_ASSETS, player_assets, game_background_asset, current_character, collectible_asset
    
    theme = THEME_DATA.get(character_name)
    if not theme:
        theme = THEME_DATA[DEFAULT_CHARACTER] 
        character_name = DEFAULT_CHARACTER 

    current_character = character_name
    # Player assets are already loaded and scaled in load_all_static_assets
    player_assets = ALL_CHARACTER_ASSETS[character_name] 
    RAW_OBSTACLE_ASSETS = []
    RAW_FLYING_OBSTACLE_ASSETS = []
    
    # 1. Load Dynamic Background (Game Background ONLY) 
    try:
        if os.path.exists(theme["game_bg_path"]):
            original_image = pygame.image.load(theme["game_bg_path"]).convert()
            game_background_asset = pygame.transform.scale(original_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
        else:
            game_background_asset = create_fallback_sprite(DARK_GREY, SCREEN_WIDTH, SCREEN_HEIGHT)
    except pygame.error:
        game_background_asset = create_fallback_sprite(DARK_GREY, SCREEN_WIDTH, SCREEN_HEIGHT)
        
    # 2. Load Ground Obstacles 
    ground_fallback_used = False
    for path in theme["obstacle_paths"]:
        try:
            if os.path.exists(path):
                original_image = pygame.image.load(path).convert_alpha()
                scaled_image = pygame.transform.scale(original_image, (OBSTACLE_BASE_SIZE, OBSTACLE_BASE_SIZE))
                RAW_OBSTACLE_ASSETS.append(scaled_image)
            else:
                raise pygame.error(f"Obstacle image not found at: {path}")
        except pygame.error:
            if not RAW_OBSTACLE_ASSETS and not ground_fallback_used: 
                 RAW_OBSTACLE_ASSETS.append(create_fallback_sprite(RED, OBSTACLE_BASE_SIZE, OBSTACLE_BASE_SIZE))
                 ground_fallback_used = True
                 
    # 3. Load Flying Obstacles 
    flying_fallback_used = False
    for path in theme["flying_obstacle_paths"]:
        try:
            if os.path.exists(path):
                original_image = pygame.image.load(path).convert_alpha()
                # Scale flying obstacles to a smaller size
                scaled_image = pygame.transform.scale(original_image, (OBSTACLE_BASE_SIZE * 0.7, FLYING_OBSTACLE_HEIGHT))
                RAW_FLYING_OBSTACLE_ASSETS.append(scaled_image)
            else:
                raise pygame.error(f"Flying obstacle image not found at: {path}")
        except pygame.error:
            if not RAW_FLYING_OBSTACLE_ASSETS and not flying_fallback_used:
                 RAW_FLYING_OBSTACLE_ASSETS.append(create_fallback_sprite(ACCENT_BLUE, OBSTACLE_BASE_SIZE * 0.7, FLYING_OBSTACLE_HEIGHT))
                 flying_fallback_used = True
            
    # 4. Load Collectible Asset 
    collectible_path = theme.get("collectible_path", "placeholder_collectible.png")
    try:
        if os.path.exists(collectible_path):
            original_image = pygame.image.load(collectible_path).convert_alpha()
            collectible_asset = pygame.transform.scale(original_image, (30, 30)) # Scaled small
        else:
            collectible_asset = create_fallback_sprite(WHITE, 30, 30)
    except pygame.error:
        collectible_asset = create_fallback_sprite(WHITE, 30, 30)

    print(f"Theme '{character_name}' loaded. Ground Obstacles: {len(RAW_OBSTACLE_ASSETS)}, Flying Obstacles: {len(RAW_FLYING_OBSTACLE_ASSETS)}")


# Initial load of static assets and the default theme
load_all_static_assets()
load_current_theme_assets(DEFAULT_CHARACTER)


# --- Button, Player, Obstacle Classes ---

class Button:
    # ... [Button class unchanged] ...
    def __init__(self, image_surface, x, y, action, text=""):
        super().__init__()
        self.image = image_surface
        self.rect = self.image.get_rect(topleft=(x, y))
        self.action = action
        self.text = text 
        self.original_image = image_surface
        self.original_rect = self.rect.copy()
        
    def draw(self, surface, mouse_pos):
        is_hovering = self.rect.collidepoint(mouse_pos)
        draw_rect = self.original_rect.move(0, -5) if is_hovering else self.original_rect
        surface.blit(self.original_image, draw_rect)

    def is_clicked(self, mouse_pos):
        return self.original_rect.collidepoint(mouse_pos)

class SimpleButton(object): 
    # ... [SimpleButton class unchanged] ...
    def __init__(self, text, x, y, width, height, action, color=DARK_GREY):
        self.text = text
        self.rect = pygame.Rect(x, y, width, height)
        self.action = action
        self.font = pygame.font.Font(None, 40)
        self.color = color
        self.hover_color = LIGHT_GREY
        self.text_color = WHITE
    def draw(self, surface, mouse_pos):
        current_color = self.color
        if self.rect.collidepoint(mouse_pos):
            current_color = self.hover_color
        
        pygame.draw.rect(surface, current_color, self.rect, border_radius=10)
        
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
        
    def is_clicked(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

class Player(pygame.sprite.Sprite):
    def __init__(self, character_name, all_assets):
        super().__init__()
        self.assets = all_assets[character_name]
        self.character_name = character_name
        
        # Dedicated assets loaded from all_assets (already scaled)
        self.run_image_full = self.assets['run'] 
        self.crouch_image_full = self.assets['crouch'] 
        self.jump_image_full = self.assets['jump']
        
        self.image = self.run_image_full
        
        self.rect = self.image.get_rect()
        self.rect.x = 50 
        self.rect.y = GROUND_HEIGHT - self.rect.height
        
        # Variables for movement
        self.gravity = 1.6  
        self.jump_strength = -30.0 
        self.y_velocity = 0
        self.is_jumping = False
        self.MAX_JUMPS = 2
        self.jumps_remaining = self.MAX_JUMPS
        
        # Crouching state
        self.is_crouching = False
        self.stand_rect_bottom = GROUND_HEIGHT 
        
    def crouch(self):
        # Can only crouch if not jumping/falling
        if not self.is_jumping and not self.is_crouching:
            self.is_crouching = True
            
            # Change image to dedicated crouch image (which may be the run image, but scaled smaller)
            self.image = self.crouch_image_full
            
            # Adjust rect to stay anchored to the ground
            old_x = self.rect.x
            # The rect is now based on the CROUCH_HEIGHT size image
            self.rect = self.image.get_rect(x=old_x, bottom=self.stand_rect_bottom)

    def stand_up(self):
        if self.is_crouching:
            self.is_crouching = False
            
            # Reset to full height image (Run image)
            self.image = self.run_image_full
            
            # Adjust rect back to full height, anchored to the ground
            old_x = self.rect.x
            self.rect = self.image.get_rect(x=old_x, bottom=self.stand_rect_bottom)

    def jump(self):
        global total_jumps_lifetime
        if self.jumps_remaining > 0 and not self.is_crouching: # Cannot jump while crouching
            self.jumps_remaining -= 1
            self.is_jumping = True
            total_jumps_lifetime += 1 
            
            jump_power = self.jump_strength if self.jumps_remaining == 1 else self.jump_strength * 0.75 
            
            self.y_velocity = jump_power 
            self.image = self.jump_image_full
            
            old_bottom = self.rect.bottom
            self.rect = self.image.get_rect(bottom=old_bottom, x=self.rect.x)

    def apply_gravity(self):
        self.y_velocity += self.gravity
        self.rect.y += self.y_velocity
        
        # Ground check
        if self.rect.bottom >= GROUND_HEIGHT:
            self.rect.bottom = GROUND_HEIGHT
            
            if self.jumps_remaining < self.MAX_JUMPS: 
                self.jumps_remaining = self.MAX_JUMPS
                
            if self.is_jumping:
                # Landed, return to run state unless key is held
                if not self.is_crouching:
                    self.image = self.run_image_full 
                    self.rect = self.image.get_rect(bottom=GROUND_HEIGHT, x=self.rect.x)
                else:
                    # Player landed while holding crouch key, switch to the dedicated crouch image
                    self.image = self.crouch_image_full
                    self.rect = self.image.get_rect(bottom=GROUND_HEIGHT, x=self.rect.x)
                    
            self.is_jumping = False
            self.y_velocity = 0
            
        elif self.is_jumping:
            self.image = self.jump_image_full

    def update(self, speed=0):
        self.apply_gravity()

class Obstacle(pygame.sprite.Sprite):
    # ... [Obstacle class unchanged] ...
    def __init__(self, obstacle_assets, obstacle_type, scale_factor=1.0):
        super().__init__()
        
        self.obstacle_type = obstacle_type # 'GROUND' or 'AIR'
        
        if not obstacle_assets:
             if self.obstacle_type == 'GROUND':
                 raw_image = create_fallback_sprite(RED, OBSTACLE_BASE_SIZE, OBSTACLE_BASE_SIZE)
             else:
                 raw_image = create_fallback_sprite(ACCENT_BLUE, OBSTACLE_BASE_SIZE * 0.7, FLYING_OBSTACLE_HEIGHT)
        else:
             raw_image = random.choice(obstacle_assets)
        
        self.width = int(raw_image.get_width() * scale_factor)
        self.height = int(raw_image.get_height() * scale_factor)
        self.raw_image = pygame.transform.scale(raw_image, (self.width, self.height))
        
        full_rect = self.raw_image.get_rect()
        
        # Collision box (always slightly smaller than the visual asset)
        self.rect = full_rect.copy() 
        
        initial_x = SCREEN_WIDTH
        
        if self.obstacle_type == 'GROUND':
            # Positioned on the ground, scaled
            self.rect.width = self.width - int(20 * scale_factor)  
            self.rect.height = self.height - int(10 * scale_factor)
            initial_y = GROUND_HEIGHT - full_rect.height 
        
        else: # 'AIR' (Flying Obstacle)
            # Collision box should be full height of the visual asset
            self.rect.width = self.width 
            self.rect.height = self.height
            initial_y = FLYING_OBSTACLE_Y
            
        self.rect.x = initial_x + (full_rect.width - self.rect.width) // 2 
        self.rect.y = initial_y + (full_rect.height - self.rect.height) // 2

    def update(self, speed):
        self.rect.x -= speed
        if self.rect.right < 0:
            self.kill()
            
    def draw(self, surface):
        # Draw the visual asset, centered around the collision rect
        x_offset = (self.raw_image.get_width() - self.rect.width) // 2
        y_offset = (self.raw_image.get_height() - self.rect.height) // 2
        draw_x = self.rect.x - x_offset
        draw_y = self.rect.y - y_offset
        surface.blit(self.raw_image, (draw_x, draw_y))

class Collectible(pygame.sprite.Sprite): # UNCHANGED
    def __init__(self, asset):
        super().__init__()
        self.image = asset
        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH + random.randint(50, 150)
        # Position slightly above the ground
        self.rect.y = GROUND_HEIGHT - self.rect.height - random.randint(30, 150)
        
    def update(self, speed):
        self.rect.x -= speed
        if self.rect.right < 0:
            self.kill()
            
    def draw(self, surface):
        surface.blit(self.image, self.rect)

class PowerUp(pygame.sprite.Sprite): # UNCHANGED
    def __init__(self, powerup_type, asset):
        super().__init__()
        self.type = powerup_type
        self.image = asset
        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH + random.randint(300, 500) 
        # Position higher up to make it feel like a bonus item
        self.rect.y = GROUND_HEIGHT - self.rect.height - random.randint(150, 250)
        
    def update(self, speed):
        self.rect.x -= speed
        if self.rect.right < 0:
            self.kill()
            
    def draw(self, surface):
        surface.blit(self.image, self.rect)


# --- Music Management Functions (Unchanged) ---
def play_menu_music():
    """Stops current music and starts playing the main menu theme indefinitely."""
    global current_music_state
    if current_music_state != 'main_menu':
        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.load(MENU_MUSIC_PATH)
            pygame.mixer.music.play(-1)
            current_music_state = 'main_menu'
        except pygame.error:
            print(f"Warning: Could not load music file {MENU_MUSIC_PATH}")

def play_character_select_music():
    """Stops current music and starts playing the character select theme indefinitely."""
    global current_music_state
    if current_music_state != 'char_select':
        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.load(CHAR_SELECT_MUSIC_PATH)
            pygame.mixer.music.play(-1)
            current_music_state = 'char_select'
        except pygame.error:
            print(f"Warning: Could not load music file {CHAR_SELECT_MUSIC_PATH}")

def play_random_game_music():
    """Randomly selects and plays an in-game track if music is not currently playing."""
    global current_music_state
    if current_music_state != 'game_active' or not pygame.mixer.music.get_busy():
        try:
            if current_music_state != 'game_active':
                pygame.mixer.music.stop()
            
            track = random.choice(GAME_MUSIC_PATHS)
            pygame.mixer.music.load(track)
            pygame.mixer.music.play(-1)
            current_music_state = 'game_active'
        except pygame.error:
            print("Warning: Could not play game music.")

def play_game_over_sound():
    """Stops music and plays the game over buzzer sound effect."""
    global current_music_state
    pygame.mixer.music.stop()
    current_music_state = 'game_over_silent' 
    if GAME_OVER_BUZZER:
        try:
            GAME_OVER_BUZZER.play()
        except pygame.error:
            print("Warning: Could not play game over sound.")


# --- Game Helper Functions ---

def display_message(text, size, color, x, y, alignment='center', shadow=False, shadow_offset=3):
    """Utility function to display a central message on the screen."""
    msg_font = pygame.font.Font(None, size) 
    
    if shadow:
        shadow_color = BLACK
        shadow_surface = msg_font.render(text, True, shadow_color)
        shadow_rect = shadow_surface.get_rect()
        
        if alignment == 'center':
            shadow_rect.center = (x + shadow_offset, y + shadow_offset)
        elif alignment == 'topleft':
            shadow_rect.topleft = (x + shadow_offset, y + shadow_offset)
        elif alignment == 'topright':
            shadow_rect.topright = (x - shadow_offset, y + shadow_offset)
            
        screen.blit(shadow_surface, shadow_rect)
        
    text_surface = msg_font.render(text, True, color)
    text_rect = text_surface.get_rect()
    
    if alignment == 'center':
        text_rect.center = (x, y)
    elif alignment == 'topleft':
        text_rect.topleft = (x, y)
    elif alignment == 'topright':
        text_rect.topright = (x, y)
        
    screen.blit(text_surface, text_rect)

def draw_powerup_status(current_time):
    """Draws active power-up statuses with remaining time."""
    global is_invincible, score_multiplier, invincibility_timer, multiplier_timer, speed_boost_active, speed_boost_timer
    
    status_y = 5 
    x_pos = SCREEN_WIDTH - 10
    
    if speed_boost_active:
        remaining_ms = max(0, speed_boost_timer - current_time)
        remaining = remaining_ms // 1000
        # Speed dampener overrides score multiplier display
        # *** MODIFIED: Changed "BOOST" to "SLOW DOWN"
        display_message(f"SLOW DOWN x{TEMP_SCORE_MULTIPLIER}: {remaining}s", 30, ACCENT_BLUE, x_pos, status_y, 'topright', shadow=True)
        status_y += 30

    elif score_multiplier > 1:
        remaining_ms = max(0, multiplier_timer - current_time)
        remaining = remaining_ms // 1000
        display_message(f"x{score_multiplier} MULTIPLIER: {remaining}s", 30, BRIGHT_GREEN, x_pos, status_y, 'topright', shadow=True)
        status_y += 30
        
    if is_invincible:
        remaining_ms = max(0, invincibility_timer - current_time)
        remaining = remaining_ms // 1000
        display_message(f"INVINCIBLE: {remaining}s", 30, GOLD, x_pos, status_y, 'topright', shadow=True)

def check_for_unlocks():
    """Checks the current score and lifetime jumps against unlock conditions."""
    global unlocked_characters, high_score, total_jumps_lifetime
    
    unlocked_new_char = False
    
    for char_name, condition in UNLOCK_CONDITIONS.items():
        if char_name not in unlocked_characters:
            if condition["type"] == "score" and high_score >= condition["threshold"]:
                unlocked_characters.add(char_name)
                print(f"Character unlocked: {char_name} (Max Score {high_score} >= {condition['threshold']})")
                unlocked_new_char = True
                
            elif condition["type"] == "jumps" and total_jumps_lifetime >= condition["threshold"]:
                unlocked_characters.add(char_name)
                print(f"Character unlocked: {char_name} (Total Jumps {total_jumps_lifetime} >= {condition['threshold']})")
                unlocked_new_char = True
                
    return unlocked_new_char

def draw_level_up():
    """Draws the LEVEL UP text with white color and semi-transparency."""
    global level_up_display_time
    
    if pygame.time.get_ticks() < level_up_display_time + LEVEL_UP_DURATION:
        
        msg_font = pygame.font.Font(None, 100)
        shadow_surface = msg_font.render("LEVEL UP!", True, BLACK) 
        text_surface = msg_font.render("LEVEL UP!", True, WHITE) 

        text_surface.set_alpha(LEVEL_UP_ALPHA)
        shadow_surface.set_alpha(LEVEL_UP_ALPHA)

        text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        shadow_rect = shadow_surface.get_rect(center=(SCREEN_WIDTH // 2 + 5, SCREEN_HEIGHT // 2 + 5))
        
        screen.blit(shadow_surface, shadow_rect)
        screen.blit(text_surface, text_rect)

def draw_main_menu():
    """Draws the main menu with Start, Characters, and High Score. Menu BG is now static."""
    global main_menu_buttons, menu_background_asset
    
    if menu_background_asset:
        screen.blit(menu_background_asset, (0, 0))
    else:
        screen.fill(BLACK) 
        
    mouse_pos = pygame.mouse.get_pos()
    
    display_message(f"HIGH SCORE: {high_score}", 36, GOLD, SCREEN_WIDTH // 2, 50, shadow=True, shadow_offset=2)

    for button in main_menu_buttons:
        button.draw(screen, mouse_pos)

def draw_character_select_screen():
    """Draws the character selection screen."""
    global back_button, selected_char_index, character_names, left_arrow_button, right_arrow_button
    global unlocked_characters, high_score, total_jumps_lifetime, UNLOCK_CONDITIONS
    
    if char_select_background_asset:
        screen.blit(char_select_background_asset, (0, 0))

    center_x = SCREEN_WIDTH // 2
    CHAR_FRAME_CENTER_Y = 320 
    
    current_char_name = character_names[selected_char_index]
    idle_image = ALL_CHARACTER_ASSETS[current_char_name]['idle'] 
    is_locked = current_char_name not in unlocked_characters
    
    rect = idle_image.get_rect(center=(center_x, CHAR_FRAME_CENTER_Y)) 
    screen.blit(idle_image, rect)
    
    pygame.draw.rect(screen, GOLD if not is_locked else BRIGHT_RED, rect.inflate(10, 10), 3, border_radius=5)
    
    CHAR_NAME_Y = CHAR_FRAME_CENTER_Y + 120 
    display_message(
        current_char_name, 
        50, 
        WHITE, 
        center_x, 
        CHAR_NAME_Y, 
        shadow=True
    )
    
    if is_locked:
        overlay = pygame.Surface((CHAR_SELECT_WIDTH, CHAR_SELECT_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180)) 
        screen.blit(overlay, rect.topleft)
        
        condition = UNLOCK_CONDITIONS[current_char_name]
        req_type = condition["type"].upper()
        threshold = condition["threshold"]
        
        if req_type == "SCORE":
             current_progress = min(high_score, threshold)
             progress_text = f"Max Score: {current_progress}/{threshold}"
        elif req_type == "JUMPS":
             current_progress = min(total_jumps_lifetime, threshold)
             progress_text = f"Total Jumps: {current_progress}/{threshold}"
        else:
             progress_text = ""
             
        LOCKED_Y = CHAR_FRAME_CENTER_Y - 30
        display_message("LOCKED", 40, BRIGHT_RED, center_x, LOCKED_Y, shadow=True)
        
        PROGRESS_Y = CHAR_FRAME_CENTER_Y + 15
        display_message(progress_text, 36, WHITE, center_x, PROGRESS_Y, shadow=True, shadow_offset=2)

    else:
        display_message("Use arrows or buttons to choose.", 30, LIGHT_GREY, center_x, 500)
        display_message("Press SPACE to confirm and START.", 30, LIGHT_GREY, center_x, 540)
    
    mouse_pos = pygame.mouse.get_pos()
    back_button.draw(screen, mouse_pos)
    left_arrow_button.draw(screen, mouse_pos)
    right_arrow_button.draw(screen, mouse_pos)
    
def draw_game_over_screen():
    """
    Draws the Game Over screen.
    MODIFIED: Removed "GAME OVER" text and separated current score and high score display.
    """
    global score, high_score, game_over_background_asset
    
    if game_over_background_asset:
        screen.blit(game_over_background_asset, (0, 0))
    else:
        screen.fill(BLACK) 
        
    center_x = SCREEN_WIDTH // 2
    
    # --- The "GAME OVER" text drawing has been removed as requested ---
    # The image is relied upon for the main "GAME OVER" graphic.

    # Display the score achieved in the current game
    current_score_y = SCREEN_HEIGHT // 2 - 100 # Adjusted position
    display_message(
        f"SCORE: {score}", # Display the score from the just-ended round
        60, 
        WHITE, 
        center_x, 
        current_score_y, 
        shadow=True, 
        shadow_offset=4 
    )

    # Display the high score
    high_score_y = current_score_y + 80 
    display_message(
        f"HIGH SCORE: {high_score}", # Display the highest score ever achieved
        50, 
        GOLD, 
        center_x, 
        high_score_y, 
        shadow=True, 
        shadow_offset=4 
    ) 

    instructions_y = SCREEN_HEIGHT * 3 // 4 
    display_message("Press SPACE to return to Main Menu", 36, LIGHT_GREY, center_x, instructions_y) 

def reset_game():
    """Reinitializes the game state for a new round."""
    global game_active, score, game_speed, player
    global level_up_display_time, current_character, current_music_state
    global is_invincible, invincibility_timer, score_multiplier, multiplier_timer, speed_boost_active, speed_boost_timer, saved_speed
    global current_environment_state 
    
    score = 0
    game_speed = INITIAL_GAME_SPEED 
    level_up_display_time = 0 
    
    # Reset Environment State
    current_environment_state = 'GROUND'
    
    # Reset Power-Up States
    is_invincible = False
    invincibility_timer = 0
    score_multiplier = 1
    multiplier_timer = 0
    speed_boost_active = False
    speed_boost_timer = 0
    saved_speed = INITIAL_GAME_SPEED # Reset saved speed
    
    # Clear all game-specific sprite groups
    all_sprites.empty()
    obstacle_group.empty()
    collectible_group.empty() 
    powerup_group.empty()     
    
    # Re-initialize the player with the *currently selected* character's assets
    player = Player(current_character, ALL_CHARACTER_ASSETS)
    all_sprites.add(player)
    
    game_active = True 
    current_music_state = 'ready_to_start_game_music' 
    
    update_obstacle_timer()
    pygame.time.set_timer(ENVIRONMENT_CHECK, ENVIRONMENT_CHANGE_INTERVAL) # Start environment timer

def handle_character_select_events(event):
    """Handles key and mouse events on the character selection screen."""
    global menu_screen, current_character, selected_char_index, character_names, unlocked_characters
    
    num_chars = len(character_names)
    new_index = selected_char_index
    
    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_RIGHT:
            new_index = (selected_char_index + 1) % num_chars
        elif event.key == pygame.K_LEFT:
            new_index = (selected_char_index - 1 + num_chars) % num_chars
        elif event.key == pygame.K_SPACE:
            current_char_name = character_names[selected_char_index]
            if current_char_name not in unlocked_characters:
                print(f"Character {current_char_name} is locked!")
                return
            
            current_character = current_char_name
            load_current_theme_assets(current_character) 
            menu_screen = 'main'
            
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        mouse_pos = event.pos
        if back_button.is_clicked(mouse_pos):
            menu_screen = back_button.action 
        
        elif left_arrow_button.is_clicked(mouse_pos):
            new_index = (selected_char_index - 1 + num_chars) % num_chars
            
        elif right_arrow_button.is_clicked(mouse_pos):
            new_index = (selected_char_index + 1) % num_chars

    if new_index != selected_char_index:
        selected_char_index = new_index
        # Load all dynamic theme assets for the new character (to show in the select screen)
        load_current_theme_assets(character_names[selected_char_index])


def update_obstacle_timer():
    """Dynamically adjusts the obstacle spawn rate based on game speed."""
    speed_ratio = game_speed / INITIAL_GAME_SPEED
    
    new_delay = max(
        MIN_SPAWN_DELAY_MS, 
        int(INITIAL_SPAWN_DELAY_MS / speed_ratio)
    )
    
    pygame.time.set_timer(OBSTACLE_SPAWN, new_delay)


# --- Game Setup ---
all_sprites = pygame.sprite.Group() 
obstacle_group = pygame.sprite.Group() 
collectible_group = pygame.sprite.Group() 
powerup_group = pygame.sprite.Group()     

player = Player(current_character, ALL_CHARACTER_ASSETS)
all_sprites.add(player)

OBSTACLE_SPAWN = pygame.USEREVENT + 1
COLLECTIBLE_SPAWN = pygame.USEREVENT + 2 
POWERUP_SPAWN = pygame.USEREVENT + 3     

# Set initial timers
pygame.time.set_timer(OBSTACLE_SPAWN, INITIAL_SPAWN_DELAY_MS) 
pygame.time.set_timer(COLLECTIBLE_SPAWN, 500) 
pygame.time.set_timer(POWERUP_SPAWN, 10000) 
# Note: ENVIRONMENT_CHECK timer is started in reset_game()

BUTTON_SIZE = 150 
BUTTON_SPACING = 50 
TOTAL_BUTTON_WIDTH = (BUTTON_SIZE * 2) + BUTTON_SPACING 
center_x = SCREEN_WIDTH // 2 
start_x = center_x - (TOTAL_BUTTON_WIDTH // 2) 
start_y = 400 

main_menu_buttons = [
    Button(start_button_asset, start_x, start_y, action='start'),
    Button(characters_button_asset, start_x + BUTTON_SIZE + BUTTON_SPACING, start_y, action='character_select'), 
]

back_button = SimpleButton("BACK", 50, 50, 120, 50, action='main') 
ARROW_BUTTON_WIDTH = 50
ARROW_BUTTON_HEIGHT = 50
CHAR_FRAME_CENTER_Y = 320 
CHAR_HORIZONTAL_OFFSET = 150 

left_arrow_button = SimpleButton(
    "<", 
    center_x - CHAR_HORIZONTAL_OFFSET - ARROW_BUTTON_WIDTH // 2, 
    CHAR_FRAME_CENTER_Y - ARROW_BUTTON_HEIGHT // 2, 
    ARROW_BUTTON_WIDTH, 
    ARROW_BUTTON_HEIGHT, 
    action='left_char', 
    color=ACCENT_BLUE
)
right_arrow_button = SimpleButton(
    ">", 
    center_x + CHAR_HORIZONTAL_OFFSET - ARROW_BUTTON_WIDTH // 2, 
    CHAR_FRAME_CENTER_Y - ARROW_BUTTON_HEIGHT // 2, 
    ARROW_BUTTON_WIDTH, 
    ARROW_BUTTON_HEIGHT, 
    action='right_char',
    color=ACCENT_BLUE
)

# --- Main Game Loop ---
running = True
while running:
    
    # --- 0. Music Management ---
    if game_active:
        play_random_game_music()
    elif menu_screen == 'main':
        play_menu_music()
    elif menu_screen == 'character_select':
        play_character_select_music()
            
    # --- 1. Event Handling ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if game_active:
            # Handle Jump and Crouch
            if event.type == pygame.KEYDOWN:
                if event.key == JUMP_KEY:
                    player.jump() 
                elif event.key == CROUCH_KEY:
                    player.crouch()
            elif event.type == pygame.KEYUP:
                if event.key == CROUCH_KEY:
                    player.stand_up()
            
        elif menu_screen == 'game_over':
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                check_for_unlocks()
                game_active = False 
                menu_screen = 'main'
                
        elif menu_screen == 'main':
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                if current_character in unlocked_characters:
                    reset_game()
                else:
                    print(f"Cannot start. Character {current_character} is locked!")
                
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: 
                mouse_pos = event.pos
                for button in main_menu_buttons:
                    if button.is_clicked(mouse_pos):
                        if button.action == 'start':
                            if current_character in unlocked_characters:
                                reset_game()
                            else:
                                print(f"Cannot start. Character {current_character} is locked!")
                        elif button.action == 'character_select': 
                            menu_screen = 'character_select'

        elif menu_screen == 'character_select': 
            handle_character_select_events(event)
            
        # Game-active Timed Events (Spawning)
        if game_active:
            
            # Environment Change Logic (controls what spawns next)
            if event.type == ENVIRONMENT_CHECK:
                
                # Randomly choose next environment element, heavily favoring GROUND now
                choice = random.choice(['GROUND', 'GROUND', 'GROUND', 'AIR'])
                
                # Prevent air obstacles from immediately following each other (for flow)
                if current_environment_state == 'AIR' and choice == 'AIR':
                    choice = 'GROUND'
                     
                if choice == 'AIR':
                    current_environment_state = 'AIR'
                    print("Environment: AIR (Flying Obstacle)")
                else:
                    current_environment_state = 'GROUND'
                    print("Environment: GROUND (Standard Obstacle)")


            if event.type == OBSTACLE_SPAWN:

                # 1. Spawn Ground Obstacles during 'GROUND' state
                if current_environment_state == 'GROUND' and RAW_OBSTACLE_ASSETS:
                    obstacle_scale = 1.0
                    if game_speed >= 16.0 and random.random() < 0.6: 
                         obstacle_scale = MAX_OBSTACLE_SCALE 
                    elif game_speed >= 11.0 and random.random() < 0.35: 
                         obstacle_scale = MAX_OBSTACLE_SCALE 
                    elif game_speed >= 7.0 and random.random() < 0.1: 
                         obstacle_scale = MAX_OBSTACLE_SCALE 
                    
                    new_obstacle = Obstacle(RAW_OBSTACLE_ASSETS, 'GROUND', scale_factor=obstacle_scale)
                    obstacle_group.add(new_obstacle)
                    all_sprites.add(new_obstacle)
                    
                # 2. Spawn Flying Obstacles during 'AIR' state
                elif current_environment_state == 'AIR' and RAW_FLYING_OBSTACLE_ASSETS:
                    new_obstacle = Obstacle(RAW_FLYING_OBSTACLE_ASSETS, 'AIR', scale_factor=1.0)
                    obstacle_group.add(new_obstacle)
                    all_sprites.add(new_obstacle)
            
            if event.type == COLLECTIBLE_SPAWN and collectible_asset: 
                # Collectibles can spawn regardless of environment type
                new_collectible = Collectible(collectible_asset)
                collectible_group.add(new_collectible)
                all_sprites.add(new_collectible)
                
            if event.type == POWERUP_SPAWN and RAW_OBSTACLE_ASSETS: 
                # Powerups can spawn regardless of environment type
                powerup_type = random.choice(POWER_UP_TYPES)
                asset = powerup_assets.get(powerup_type, powerup_assets["Invincibility"])
                new_powerup = PowerUp(powerup_type, asset)
                powerup_group.add(new_powerup)
                all_sprites.add(new_powerup)
            
    # --- 2. Game Logic (Only required for active game) ---
    if game_active:
        current_time = pygame.time.get_ticks()
        
        # Power-Up Timers and States 
        if speed_boost_active and current_time > speed_boost_timer:
            speed_boost_active = False
            
            # *** MODIFIED LOGIC: Restore Speed ***
            game_speed = saved_speed # Restore the speed it was before the boost
            score_multiplier = 1 
            update_obstacle_timer()
            
            print(f"Speed Dampener ended. Speed restored to {game_speed}")

        if is_invincible and current_time > invincibility_timer:
            is_invincible = False
            print("Invincibility ended.")

        if score_multiplier > 1 and not speed_boost_active and current_time > multiplier_timer:
            score_multiplier = 1
            print("Score Multiplier ended.")

        # Collision with Collectibles (small score bonus) (Unchanged)
        collected_collectibles = pygame.sprite.spritecollide(player, collectible_group, True)
        if collected_collectibles:
            score += len(collected_collectibles) * COLLECTIBLE_SCORE

        # Collision with PowerUps (applies temporary effects) 
        collected_powerups = pygame.sprite.spritecollide(player, powerup_group, True)
        for powerup in collected_powerups:
            start_time = pygame.time.get_ticks()
            
            if powerup.type == "Invincibility":
                is_invincible = True
                invincibility_timer = start_time + INVINCIBILITY_DURATION
                print("PowerUp: Invincibility Active!")
            
            elif powerup.type == "ScoreMultiplier":
                if not speed_boost_active:
                    score_multiplier = 2
                    multiplier_timer = start_time + MULTIPLIER_DURATION
                    print("PowerUp: Score Multiplier Active (x2)!")

            elif powerup.type == "SpeedBoost":
                # *** MODIFIED LOGIC: Speed Dampener Activation ***
                speed_boost_active = True
                score_multiplier = TEMP_SCORE_MULTIPLIER 
                
                saved_speed = game_speed # Save the current speed
                game_speed = INITIAL_GAME_SPEED # Set speed to the initial speed (7.0)
                speed_boost_timer = start_time + SPEED_BOOST_DURATION
                update_obstacle_timer() # Immediately update spawn rate
                
                print(f"PowerUp: Speed Dampener Active (x{TEMP_SCORE_MULTIPLIER} Score, Speed reduced to {INITIAL_GAME_SPEED})!")
            
        # Score Update (Unchanged)
        prev_score = score
        score += BASE_SCORE_TICK * score_multiplier 

        # Collision with Obstacles (Simplified - Gap fall check removed)
        if pygame.sprite.spritecollideany(player, obstacle_group):
            if not is_invincible:
                if score > high_score:
                    high_score = score
                
                game_active = False 
                menu_screen = 'game_over' 
                play_game_over_sound() 
            else:
                # If invincible, destroy the obstacle on collision
                collisions = pygame.sprite.spritecollide(player, obstacle_group, True)
                if collisions:
                     print("Invincible crash! Obstacle destroyed.")
        
        # Game updates
        player.update()
        obstacle_group.update(game_speed)
        collectible_group.update(game_speed) 
        powerup_group.update(game_speed)     
        
        # Level Up Logic
        if score > 0 and (score // SCORE_LEVEL_UP) > (prev_score // SCORE_LEVEL_UP):
            
            if not speed_boost_active:
                game_speed += SPEED_INCREMENT 
                game_speed = min(game_speed, MAX_SPEED) 
            
            update_obstacle_timer()
            
            level_up_display_time = pygame.time.get_ticks()
            
    # --- 3. Drawing ---
    
    if game_active:
        if game_background_asset:
            screen.blit(game_background_asset, (0, 0))
        else:
            screen.fill(DARK_GREY)

        # Draw Collectibles and PowerUps first so they appear behind the player
        for sprite in collectible_group:
            sprite.draw(screen)
        for sprite in powerup_group:
            sprite.draw(screen)
            
        # Draw the Ground (always drawn now)
        pygame.draw.line(screen, DARK_GREY, (0, GROUND_HEIGHT), (SCREEN_WIDTH, GROUND_HEIGHT), 5) 
        
        # Draw Player and Obstacles
        for sprite in all_sprites:
            if isinstance(sprite, Player):
                screen.blit(sprite.image, sprite.rect) 
            elif isinstance(sprite, Obstacle):
                sprite.draw(screen) 
        
        # Display current level, score, and multiplier status
        current_level = (int(game_speed) - int(INITIAL_GAME_SPEED)) // int(SPEED_INCREMENT) + 1
        score_text = f'Level: {current_level} | Speed: {game_speed:.1f} | Score: {score}'
        
        display_message(score_text, 36, WHITE, 5, 5, 'topleft') 
        
        # Draw Power-Up status indicators
        draw_powerup_status(current_time)
        
        # Draw current environment status 
        display_message(f"ENV: {current_environment_state}", 25, LIGHT_GREY, 5, 40, 'topleft')
        
        draw_level_up()
        
    else:
        if menu_screen == 'main':
            draw_main_menu()
        elif menu_screen == 'character_select': 
            draw_character_select_screen()
        elif menu_screen == 'game_over':
            draw_game_over_screen() 

    pygame.display.flip()
    clock.tick(FPS)

# --- Cleanup ---
pygame.mixer.music.stop()
pygame.quit()
