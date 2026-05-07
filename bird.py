import random 
import sys
import os
import pygame
from pygame.locals import * # Basic pygame imports

# Get the directory of the current script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Global Variables for the game
FPS = 32    
SCREENWIDTH = 289
SCREENHEIGHT = 511
SCREEN = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT))
GROUNDY = SCREENHEIGHT * 0.8
GAME_SPRITES = {}
GAME_SOUNDS = {}
PLAYER = os.path.join(BASE_DIR, 'gallery/sprites/bird.png')
BACKGROUND = os.path.join(BASE_DIR, 'gallery/sprites/background.png')
PIPE = os.path.join(BASE_DIR, 'gallery/sprites/pipe.png')
HIGHSCORE_FILE = os.path.join(BASE_DIR, 'highscore.txt')
IS_MUTED = False

def play_sound(sound_name):
    if not IS_MUTED and sound_name in GAME_SOUNDS:
        GAME_SOUNDS[sound_name].play()

def get_highscore():
    try:
        with open(HIGHSCORE_FILE, "r") as f:
            return int(f.read())
    except (FileNotFoundError, ValueError):
        return 0

def update_highscore(score):
    highscore = get_highscore()
    if score > highscore:
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(score))
        return True
    return False

def welcomeScreen():
    """
    Shows welcome images on the screen
    """

    playerx = int(SCREENWIDTH/5)
    playery = int((SCREENHEIGHT - GAME_SPRITES['player'].get_height())/2)
    messagex = int((SCREENWIDTH - GAME_SPRITES['message'].get_width())/2)
    messagey = int(SCREENHEIGHT*0.13)
    basex = 0
    highscore = get_highscore()
    
    while True:
        for event in pygame.event.get():
            # if user clicks on cross button, close the game
            if event.type == QUIT or (event.type==KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()

            # Mute/Unmute toggle
            elif event.type == KEYDOWN and event.key == K_m:
                global IS_MUTED
                IS_MUTED = not IS_MUTED

            # If the user presses space or up key, start the game for them
            elif event.type==KEYDOWN and (event.key==K_SPACE or event.key == K_UP):
                return
            else:
                SCREEN.blit(GAME_SPRITES['background'], (0, 0))    
                SCREEN.blit(GAME_SPRITES['player'], (playerx, playery))    
                SCREEN.blit(GAME_SPRITES['message'], (messagex,messagey ))    
                SCREEN.blit(GAME_SPRITES['base'], (basex, GROUNDY))
                
                # Show High Score
                font = pygame.font.SysFont('Arial', 20, bold=True)
                hs_text = font.render(f"High Score: {highscore}", True, (255, 255, 255))
                SCREEN.blit(hs_text, (SCREENWIDTH/2 - hs_text.get_width()/2, SCREENHEIGHT * 0.85))
                
                if IS_MUTED:
                    mute_text = font.render("MUTED", True, (255, 0, 0))
                    SCREEN.blit(mute_text, (10, 10))

                pygame.display.update()
                FPSCLOCK.tick(FPS)

def mainGame():
    score = 0
    playerx = int(SCREENWIDTH/5)
    playery = int(SCREENWIDTH/2)
    basex = 0

    # Create 2 pipes for blitting on the screen
    newPipe1 = getRandomPipe()
    newPipe2 = getRandomPipe()

    # my List of upper pipes
    upperPipes = [
        {'x': SCREENWIDTH+200, 'y':newPipe1[0]['y']},
        {'x': SCREENWIDTH+200+(SCREENWIDTH/2), 'y':newPipe2[0]['y']},
    ]
    # my List of lower pipes
    lowerPipes = [
        {'x': SCREENWIDTH+200, 'y':newPipe1[1]['y']},
        {'x': SCREENWIDTH+200+(SCREENWIDTH/2), 'y':newPipe2[1]['y']},
    ]

    pipeVelX = -4
    playerVelY = -9
    playerMaxVelY = 10
    playerMinVelY = -8
    playerAccY = 1

    playerFlapAccv = -8 # velocity while flapping
    playerFlapped = False # It is true only when the bird is flapping

    bird_rotation = 0 # To tilt the bird

    while True:
        # Increase speed based on score (Difficulty Scaling)
        pipeVelX = -4 - (score // 5)
        
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                if playery > 0:
                    playerVelY = playerFlapAccv
                    playerFlapped = True
                    play_sound('wing')

            # Mute/Unmute toggle
            if event.type == KEYDOWN and event.key == K_m:
                IS_MUTED = not IS_MUTED


        crashTest = isCollide(playerx, playery, upperPipes, lowerPipes) # This function will return true if the player is crashed
        if crashTest:
            return score    

        #check for score
        playerMidPos = playerx + GAME_SPRITES['player'].get_width()/2
        for pipe in upperPipes:
            pipeMidPos = pipe['x'] + GAME_SPRITES['pipe'][0].get_width()/2
            if pipeMidPos<= playerMidPos < pipeMidPos +4:
                score +=1
                print(f"Your score is {score}") 
                play_sound('point')


        if playerVelY <playerMaxVelY and not playerFlapped:
            playerVelY += playerAccY

        if playerFlapped:
            playerFlapped = False            
        playerHeight = GAME_SPRITES['player'].get_height()
        playery = playery + min(playerVelY, GROUNDY - playery - playerHeight)

        # move pipes to the left
        for upperPipe , lowerPipe in zip(upperPipes, lowerPipes):
            upperPipe['x'] += pipeVelX
            lowerPipe['x'] += pipeVelX

        # Add a new pipe when the first is about to cross the leftmost part of the screen
        if 0<upperPipes[0]['x']<5:
            newpipe = getRandomPipe()
            upperPipes.append(newpipe[0])
            lowerPipes.append(newpipe[1])

        # if the pipe is out of the screen, remove it
        if upperPipes[0]['x'] < -GAME_SPRITES['pipe'][0].get_width():
            upperPipes.pop(0)
            lowerPipes.pop(0)
        
        # Update Bird Rotation (Tilting)
        bird_rotation = -playerVelY * 3
        if bird_rotation > 30: bird_rotation = 30
        if bird_rotation < -90: bird_rotation = -90
        rotated_bird = pygame.transform.rotate(GAME_SPRITES['player'], bird_rotation)

        # Night Cycle Logic
        is_night = (score // 10) % 2 == 1
        
        # Lets blit our sprites now
        bg = GAME_SPRITES['background'].copy()
        if is_night:
            bg.fill((50, 50, 100), special_flags=pygame.BLEND_RGB_MULT)
            
        SCREEN.blit(bg, (0, 0))
        for upperPipe, lowerPipe in zip(upperPipes, lowerPipes):
            SCREEN.blit(GAME_SPRITES['pipe'][0], (upperPipe['x'], upperPipe['y']))
            SCREEN.blit(GAME_SPRITES['pipe'][1], (lowerPipe['x'], lowerPipe['y']))

        SCREEN.blit(GAME_SPRITES['base'], (basex, GROUNDY))
        SCREEN.blit(rotated_bird, (playerx, playery))
        myDigits = [int(x) for x in list(str(score))]
        width = 0
        for digit in myDigits:
            width += GAME_SPRITES['numbers'][digit].get_width()
        Xoffset = (SCREENWIDTH - width)/2

        for digit in myDigits:
            SCREEN.blit(GAME_SPRITES['numbers'][digit], (Xoffset, SCREENHEIGHT*0.12))
            Xoffset += GAME_SPRITES['numbers'][digit].get_width()
        pygame.display.update()
        FPSCLOCK.tick(FPS)

def isCollide(playerx, playery, upperPipes, lowerPipes):
    player_rect = pygame.Rect(playerx, playery, GAME_SPRITES['player'].get_width(), GAME_SPRITES['player'].get_height())
    
    if playery > GROUNDY - 25 or playery < 0:
        play_sound('hit')
        return True
    
    for pipe in upperPipes:
        pipe_rect = pygame.Rect(pipe['x'], pipe['y'], GAME_SPRITES['pipe'][0].get_width(), GAME_SPRITES['pipe'][0].get_height())
        if player_rect.colliderect(pipe_rect):
            play_sound('hit')
            return True

    for pipe in lowerPipes:
        pipe_rect = pygame.Rect(pipe['x'], pipe['y'], GAME_SPRITES['pipe'][1].get_width(), GAME_SPRITES['pipe'][1].get_height())
        if player_rect.colliderect(pipe_rect):
            play_sound('hit')
            return True

    return False

def gameOverScreen(score):
    """
    Shows game over screen
    """
    new_record = update_highscore(score)
    highscore = get_highscore()
    
    font_large = pygame.font.SysFont('Arial', 40, bold=True)
    font_small = pygame.font.SysFont('Arial', 20, bold=True)
    
    while True:
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                return
            
            # Mute/Unmute toggle
            if event.type == KEYDOWN and event.key == K_m:
                IS_MUTED = not IS_MUTED

        SCREEN.blit(GAME_SPRITES['background'], (0, 0))
        SCREEN.blit(GAME_SPRITES['base'], (0, GROUNDY))
        
        go_text = font_large.render("GAME OVER", True, (255, 0, 0))
        score_text = font_small.render(f"Score: {score}", True, (255, 255, 255))
        hs_text = font_small.render(f"High Score: {highscore}", True, (255, 255, 255))
        retry_text = font_small.render("Press SPACE to Retry", True, (255, 255, 0))
        
        SCREEN.blit(go_text, (SCREENWIDTH/2 - go_text.get_width()/2, SCREENHEIGHT*0.3))
        SCREEN.blit(score_text, (SCREENWIDTH/2 - score_text.get_width()/2, SCREENHEIGHT*0.45))
        SCREEN.blit(hs_text, (SCREENWIDTH/2 - hs_text.get_width()/2, SCREENHEIGHT*0.52))
        
        if new_record:
            new_text = font_small.render("NEW RECORD!", True, (0, 255, 0))
            SCREEN.blit(new_text, (SCREENWIDTH/2 - new_text.get_width()/2, SCREENHEIGHT*0.4))
            
        SCREEN.blit(retry_text, (SCREENWIDTH/2 - retry_text.get_width()/2, SCREENHEIGHT*0.7))
        
        pygame.display.update()
        FPSCLOCK.tick(FPS)

def getRandomPipe():
    """
    Generate positions of two pipes(one bottom straight and one top rotated ) for blitting on the screen
    """
    pipeHeight = GAME_SPRITES['pipe'][0].get_height()
    offset = SCREENHEIGHT/3
    y2 = offset + random.randrange(0, int(SCREENHEIGHT - GAME_SPRITES['base'].get_height()  - 1.2 *offset))
    pipeX = SCREENWIDTH + 10
    y1 = pipeHeight - y2 + offset
    pipe = [
        {'x': pipeX, 'y': -y1}, #upper Pipe
        {'x': pipeX, 'y': y2} #lower Pipe
    ]
    return pipe






if __name__ == "__main__":
    # This will be the main point from where our game will start
    pygame.init() # Initialize all pygame's modules
    FPSCLOCK = pygame.time.Clock()
    pygame.display.set_caption('Flappy Bird ')
    GAME_SPRITES['numbers'] = ( 
        pygame.image.load(os.path.join(BASE_DIR, 'gallery/sprites/0.png')).convert_alpha(),
        pygame.image.load(os.path.join(BASE_DIR, 'gallery/sprites/1.png')).convert_alpha(),
        pygame.image.load(os.path.join(BASE_DIR, 'gallery/sprites/2.png')).convert_alpha(),
        pygame.image.load(os.path.join(BASE_DIR, 'gallery/sprites/3.png')).convert_alpha(),
        pygame.image.load(os.path.join(BASE_DIR, 'gallery/sprites/4.png')).convert_alpha(),
        pygame.image.load(os.path.join(BASE_DIR, 'gallery/sprites/5.png')).convert_alpha(),
        pygame.image.load(os.path.join(BASE_DIR, 'gallery/sprites/6.png')).convert_alpha(),
        pygame.image.load(os.path.join(BASE_DIR, 'gallery/sprites/7.png')).convert_alpha(),
        pygame.image.load(os.path.join(BASE_DIR, 'gallery/sprites/8.png')).convert_alpha(),
        pygame.image.load(os.path.join(BASE_DIR, 'gallery/sprites/9.png')).convert_alpha(),
    )

    GAME_SPRITES['message'] = pygame.image.load(os.path.join(BASE_DIR, 'gallery/sprites/message.png')).convert_alpha()
    GAME_SPRITES['base'] = pygame.image.load(os.path.join(BASE_DIR, 'gallery/sprites/base.png')).convert_alpha()
    GAME_SPRITES['pipe'] = (pygame.transform.rotate(pygame.image.load(PIPE).convert_alpha(), 180), 
    pygame.image.load(PIPE).convert_alpha()
    )

    # Game sounds
    GAME_SOUNDS['die'] = pygame.mixer.Sound(os.path.join(BASE_DIR, 'gallery/audio/die.wav'))
    GAME_SOUNDS['hit'] = pygame.mixer.Sound(os.path.join(BASE_DIR, 'gallery/audio/hit.wav'))
    GAME_SOUNDS['point'] = pygame.mixer.Sound(os.path.join(BASE_DIR, 'gallery/audio/point.wav'))
    GAME_SOUNDS['swoosh'] = pygame.mixer.Sound(os.path.join(BASE_DIR, 'gallery/audio/swoosh.wav'))
    GAME_SOUNDS['wing'] = pygame.mixer.Sound(os.path.join(BASE_DIR, 'gallery/audio/wing.wav'))

    GAME_SPRITES['background'] = pygame.image.load(BACKGROUND).convert()
    GAME_SPRITES['player'] = pygame.image.load(PLAYER).convert_alpha()

    while True:
        welcomeScreen() # Shows welcome screen to the user until he presses a button
        score = mainGame() # This is the main game function 
        gameOverScreen(score) # Shows game over screen