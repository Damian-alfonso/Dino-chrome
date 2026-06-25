# 1) Librerias
import pgzrun
from pgzero.actor import Actor
from random import randint, choice
import os 

# 2) Configurar pantalla
os.environ["SDL_VIDEO_CENTERED"] = "1" # Centra la pantalla

WIDTH = 1000 # Ancho
HEIGHT = 500 # Alto

GROUND_Y = 392 # Alto del suelo 
GROUND_WIDTH = 642 # Ancho del suelo 

# 3) Variables
score= 0 # Puntaje
lives = 3 # Vidas

level = 1 # Nivel de inicio 
max_levels = 5 # Cantidad de niveles

game_state = "level_intro" # Intro
intro_timer = 2 # Tiempo de intro 

# Variables propias del dino
gravity = 0.8 
jump_strength = -16 
velocity_y = 0

obstacle_speed = 6

animation_timer = 0
bird_animation_timer = 0

ground_x = 0 

# 4) Sonidos
jump_sound = sounds.jump
lose_sound = sounds.lose
points_sound = sounds._100points

# 5) Actores
dino = Actor("dino1")
dino.pos = (120, GROUND_Y)

cloud = Actor("cloud")
cloud.pos = (900, 100)

cactus = Actor("cactus1")
cactus.pos = (1100, GROUND_Y)

bird = Actor("ptero1")
bird.pos = (1400, 300)

# 6) nivel
def setup_level():
    global obstacle_speed
    obstacle_speed = 4 + level * 2


# 7) perder vida
def lose_live():
    global lives, game_state

    lose_sound.play()

    lives -= 1

    if lives <= 0:
        game_state = "game_over" 
    else:
        cactus.left = WIDTH + 300
        bird.left = WIDTH + 600 


# 8) pasar nivel
def next_level():
    global game_state, intro_timer, level

    level += 1

    if level > max_levels:
        game_state = "win"

    else:
        setup_level()
        game_state = "level_intro"
        intro_timer = 2 


# 9) resetear
def reset_game():
    global score, lives, level, velocity_y, game_state, intro_timer       

    score = 0
    lives = 3
    level = 1

    velocity_y = 0

    dino.pos = (120, GROUND_Y)
    bird.pos = (1100, GROUND_Y)
    bird.pos = (1400, 300)

    setup_level()

    game_state = "level_intro"
    intro_timer = 2


# 10) Inicio
setup_level()

# 11) Update -> bucle con la logica del juego
def update(dt):
    global velocity_y, animation_timer, bird_animation_timer, score, intro_timer, game_state, ground_x

    # level intro 
    if game_state == "level_intro":
        intro_timer -= dt
        if intro_timer <= 0:
            game_state = "playing"
        return
    if game_state != "playing":
        return
    

    # suelo 
    ground_x -= obstacle_speed

    if ground_x <= -GROUND_WIDTH:
         ground_x += GROUND_WIDTH
 
    # Animacion dino
    if dino.y < GROUND_Y:
        dino.image = "dino_jumping"
    elif keyboard.down:
        animation_timer += dt 

        if animation_timer > 0.1:
            if dino.image == "dino_ducking1":
                dino.image = "dino_ducking2"
            else:
                dino.image = "dino_ducking1"
            animation_timer = 0
    else:
        animation_timer += dt 

        if animation_timer > 0.1:
             if dino.image == "dino1":
                 dino.image = "dino2"
             else:
                dino.image = "dino1"
             animation_timer = 0 

    # gravedad
    velocity_y += gravity
    dino.y += velocity_y

    if dino.y > GROUND_Y:
        dino.y = GROUND_Y

        velocity_y = 0 
        
    # Nube 
    cloud.x -= 1

    if cloud.right < 0:
        cloud.left = WIDTH
        cloud.y = randint(60, 180)

    # Cactus
    cactus.x -= obstacle_speed

    if cactus.right < 0:
        cactus.left = WIDTH + randint(200,500)
        cactus.image = choice(["cactus1","cactus2","cactus3","cactus4","cactus5","cactus6"])

        score += 1
        if score % 10 == 0:
            points_sound.play()

    # Pajaro
    if level >= 3:
        bird_animation_timer += dt

        if bird_animation_timer > 0.1:
            if bird.image == "ptero1":
                bird.image = "ptero2"
            else:
                bird.image = "ptero1"

            bird_animation_timer = 0

        bird.x -= obstacle_speed + 2

        if bird.right < 0:
            bird.left = WIDTH + randint(500, 900)
            bird.y = randint(260, 330)
    # Colisiones
    if dino.colliderect(cactus):
        lose_live()

    if level >= 3:
        if dino.colliderect(bird):
            lose_live()

    # Niveles
    if score >= level * 20:
        next_level()
# 12) Bucle draw -> 60 frames / segundo 
def draw():
    screen.clear()
    screen.fill((255, 255, 255))

    # Level intro 
    if game_state == "level_intro":
        screen.draw.text(f"LEVEL {level}", center=(WIDTH / 2, HEIGHT / 2), fontsize=80, color="black")

        return
    
    # Game over 
    if game_state == "game_over":
        screen.draw.text("GAME OVER ", center=(WIDTH / 2, HEIGHT / 2), fontsize=80, color="red")
       
        screen.draw.text("PREES SPACE TO RESTART ", center=(WIDTH / 2, HEIGHT / 2 + 60), fontsize=35, color="black")

        return

        

    # Win
    if game_state == "win":
        screen.draw.text("YOU WIN ", center=(WIDTH / 2, HEIGHT / 2), fontsize=80, color="green")

        return

    # Background
    for i in range(4):
        screen.blit("ground",(ground_x + i * GROUND_WIDTH,  410))

    cloud.draw()
    dino.draw()
    cactus.draw()

    if level >= 3:
        bird.draw()

    # UI -> User Interface 
    screen.draw.text(f"Score {score}", (20,20), fontsize=35, color="black")
    screen.draw.text(f"Lives {lives}", (20,60), fontsize=35, color="black")
    screen.draw.text(f"Level {level}", (20,100), fontsize=35, color="black")

# 13) Teclado
def on_key_down(key):
    global velocity_y

    if game_state == "playing":
        if key == keys.SPACE:
            if dino.y >= GROUND_Y:
                jump_sound.play()
                velocity_y = jump_strength
        if key == keys.UP:
            if dino.y >= GROUND_Y:
                jump_sound.play()
                velocity_y = jump_strength
    elif game_state == "game_over":
        if key == keys.SPACE:
            reset_game()

pgzrun.go()