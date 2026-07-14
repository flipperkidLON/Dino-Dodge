import pygame, random

pygame.init()
pygame.font.init()

def checkQuit(events):
    for event in events:
        if event.type == pygame.QUIT:
            return True
    return False

def displayRect(dimensions, colour, center=False):
    location = dimensions[:]
    if center:
        location[0] -= location[2]//2
        location[1] -= location[3]//2
    return pygame.draw.rect(dis, colour, location)

def displayMessage(msg, loc, colour="white", size=25, center=False):
    comicSans = pygame.freetype.SysFont('Consolas', size)
    text_surface, rect = comicSans.render(str(msg), colour)

    if center:
        text_rect = text_surface.get_rect(center=loc)
        return dis.blit(text_surface, text_rect)
    else:
        text_rect = text_surface.get_rect(topleft=loc)
        return dis.blit(text_surface, text_rect)

def loadImage(imageSrc):
    return pygame.image.load("./images/" + imageSrc)

def displayImage(imageObj, loc, scale=1, center=False, flipHoritzonal=False):
    size = imageObj.get_size()
    width = size[0] * scale
    height = size[1] * scale
    imp = pygame.transform.scale(imageObj, (width, height))
    if flipHoritzonal:
        imp = pygame.transform.flip(imp, True, False)
    coord = loc[:]
    if center:
        coord[0] -= width//2
        coord[1] -= height//2
    dis.blit(imp, coord)
    return {"co": coord, "mask": pygame.mask.from_surface(imp)}

def checkPixelsCollide(img1, img2):
    mask1 = img1["mask"]
    mask2 = img2["mask"]

    offset_x = img2["co"][0] - img1["co"][0]
    offset_y = img2["co"][1] - img1["co"][1]
    offset = (offset_x, offset_y)

    return mask1.overlap(mask2, offset) is not None

SCREEN_WIDTH = 1075
SCREEN_HEIGHT = 716
dis = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Dino Dodge")
clock = pygame.time.Clock()


# ///////////////////////////////////////////////////////////////////////////


# Load images

B2 = loadImage("background2.png")
B3 = loadImage("background3.jpg")
B4 = loadImage("background4.jpg")
dino = loadImage("dino.png")
moondino = loadImage("moondino.png")
S = loadImage("shield.png")
meteorsImgs = [loadImage(f"meteor{i}.png") for i in range(1, 7)]
waring = loadImage("waringmeteor.jpg")

# Game variables

DX = 535; DY = 550
meteors = []
frames = 0
shieldactive = 0; charge = 0
menu = True
score = 0; high_score = 0; score_holder = ""
facing_left = False
typing = False; name_buffer = ""; MAX_NAME = 3
points = 75
B3_unlocked = False; B4_unlocked = False
B3_equipped = False; B4_equipped = False
B2_equipped = True
angle = 0

# start game

while True:
    events = pygame.event.get()
    if checkQuit(events):
        break

    keys = pygame.key.get_pressed()
    dis.fill("white")
    mouse_x, mouse_y = pygame.mouse.get_pos()
    frames += 1
    time = frames // 30  

    box3E = displayMessage("EQUIP", [790,180], "blue", 25, True)
    box4E = displayMessage("EQUIP", [960,180], "blue", 25, True)

    # menu

    if menu:
        b2 = displayImage(B2, [0, 0], 0.75)
        displayRect([705, 25, 700, 170], "gray")
        b3 = displayImage(B3, [720, 30], 0.1)
        b4 = displayImage(B4, [870, 30], 0.1)
        displayMessage("Dino Dodge", [SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50], "black", 60, True)
        displayMessage("press Space to begin game", [SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2 + 20], "Blue", 30)
        displayMessage("High Score: ", [130,60], "black", 30, True)
        displayMessage(str(high_score), [230,60], "black", 30, True)

        if score_holder:
            displayMessage(score_holder, [280,60], "black", 30, True)
        displayMessage("points: ", [97,100], "black", 30, True)
        displayMessage(str(points), [170,100], "black", 30, True)

        # background unlocks

        if B3_unlocked == False:
            box3 = displayRect([732, 135,120 , 30], "darkgray")
            displayMessage("cost: 25", [790,150], "red", 25, True)
        if B4_unlocked == False:
            box4 = displayRect([900, 135,120 , 30], "darkgray")
            displayMessage("cost: 50", [960,150], "red", 25, True)
        if B3_unlocked == True and B3_equipped == False:
            displayRect([750, 163, 80 , 30], "darkgray")
            displayMessage("unlocked", [790,150], "green", 25, True)
            displayMessage("EQUIP", [790,180], "blue", 25, True)
        if B4_unlocked == True and B4_equipped == False:
            displayRect([920, 163, 80 , 30], "darkgray")
            displayMessage("unlocked", [960,150], "green", 25, True)
            displayMessage("EQUIP", [960,180], "blue", 25, True)
        if B2_equipped == True:
            bg = "b2"
        if B3_equipped == True:
            bg = "b3"
            displayRect([730, 163, 124 , 30], "darkgray")
            displayMessage("unlocked", [790,150], "green", 25, True)
            displayMessage("EQUIPPED", [790,180], "blue", 25, True)
        if B4_equipped == True:
            bg = "b4"
            displayRect([900, 163,124 , 30], "darkgray")
            displayMessage("unlocked", [960,150], "green", 25, True)
            displayMessage("EQUIPPED", [960,180], "blue", 25, True)

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if box3.collidepoint(mouse_x, mouse_y) and points >= 25 and B3_unlocked == False:
                    B3_unlocked = True; points -= 25; box3E = displayRect([750, 163, 80 , 30], "darkgray")
                if box4.collidepoint(mouse_x, mouse_y) and points >= 50 and B4_unlocked == False:
                    B4_unlocked = True; points -= 50; box4E = displayRect([920, 163, 80 , 30], "darkgray")

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if box3E.collidepoint(mouse_x, mouse_y) and B3_unlocked == True:
                    B3_equipped = True; B4_equipped = False
                if box4E.collidepoint(mouse_x, mouse_y) and B4_unlocked == True:
                    B4_equipped = True; B3_equipped = False

        if keys[pygame.K_SPACE]:
            menu = False; meteors = []; frames = 0; DX = 535; DY = 550; shieldactive = 0; charge = 0; score = 0; typing = False; name_buffer = ""

        pygame.display.update()
        clock.tick(30)
        continue

    # display screen until death
    DINO = dino; angle = 0
    if B3_equipped == True:
        displayImage(B3, [0, 0], 0.75)
    if B4_equipped == True:
        displayImage(B4, [0, 0], 0.75)
    if B3_equipped == False and B4_equipped == False:
        displayImage(B2, [0, 0], 0.75)
    if B3_equipped and score >= 10:
        displayImage(waring, [0, 0], 2)
        if score >= 10:
            displayImage(waring, [100, 0], 1.2)
            if score >= 10:
                displayImage(waring, [100, 0], 0.6)
                if score >= 10:
                    displayImage(waring, [100, 0], 0.3)
                    if score >= 10:
                        displayImage(waring, [100, 0], 0.15)
                        if score >= 10:
                            displayImage(waring, [100, 0], 0.075)
    
    displayMessage("Time: ", [80, 90], "purple", 40, True)
    displayMessage(str(time), [140, 92], "purple", 40, True)
    displayMessage("score: ", [80, 130], "purple", 40, True)
    displayMessage(str(score), [140, 130], "purple", 40, True)
    if bg == "b4":
        DINO = moondino
    Ddino = displayImage(DINO, [DX, DY], 0.4, False, facing_left)

    # dino movement

    if bg == "b2":
        if keys[pygame.K_d] and DX + 15 < 1000:
            DX += 15; facing_left = False
        if keys[pygame.K_a] and DX - 15 > 20:
            DX -= 15; facing_left = True
        if keys[pygame.K_s] and DY + 15 < 630:
            DY += 15
        if keys[pygame.K_w] and DY - 15 > 505:
            DY -= 15
    if bg == "b3":
        if keys[pygame.K_d] and DX + 15 < 1000:
            DX += 15; facing_left = False
        if keys[pygame.K_a] and DX - 15 > 20:
            DX -= 15; facing_left = True
        if keys[pygame.K_s] and DY + 15 < 630:
            DY += 15
        if keys[pygame.K_w] and DY - 15 > 50:
            DY -= 15

    if bg == "b4":
        if keys[pygame.K_d] and DX + 15 < 1000:
            DX += 10; facing_left = False
        if keys[pygame.K_a] and DX - 15 > 20:
            DX -= 10; facing_left = True
        if keys[pygame.K_s] and DY + 15 < 630:
            DY += 5
        if keys[pygame.K_w] and DY - 15 > 450:
            DY -= 5

    # shield code

    if shieldactive > 0:
        shieldactive -= 1
        displayImage(S, [DX, 520], 0.4)

    if charge < 100:
        charge += 1

    if keys[pygame.K_SPACE] and charge >= 100:
        shieldactive = 30; charge = 0

    displayRect([20, 20, 100, 15], "black")
    if charge >= 100:
        displayRect([20, 20, charge, 15], "cyan")
    elif charge >= 67:
        displayRect([20, 20, charge, 15], "green")
    elif charge >= 33:
        displayRect([20, 20, charge, 15], "yellow")
    else:
        displayRect([20, 20, charge, 15], "red")

    # meteor code

    max_meteors = time // 3 + 1  
    while len(meteors) < max_meteors:
        meteors.append([random.randint(50, SCREEN_WIDTH - 50), -60, 0])

    newMeteor = []
    for m in meteors:
        m_x, m_y, frame = m

        if frames % 4 == 0:
            frame = (frame + 1) % 6

        if bg == "b3":
            img = waring
            meteor_obj = displayImage(img, [m_x, m_y], 0.2)

        m_y += 10

        if bg in ["b2","b4"]:
            img = meteorsImgs[frame]
            meteor_obj = displayImage(img, [m_x, m_y], 0.7)

        # check for collision, display death screen, high score

        if checkPixelsCollide(Ddino, meteor_obj) and shieldactive == 0:
            time_final = time; death = True
            if score > high_score:
                high_score = score; typing = True; name_buffer = ""
            else:
                typing = False
        
            while death:
                events = pygame.event.get()
                if checkQuit(events):
                    pygame.quit()
                    quit()

                keys = pygame.key.get_pressed()
                dis.fill("black")
                displayMessage("YOU DIED", [SCREEN_WIDTH//2 - 20, SCREEN_HEIGHT//2 - 20], "red", 75, True)
                displayMessage("press Space to restart game", [SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 60], "red", 35, True)
                displayMessage("score:", [SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 100], "red", 35, True)
                displayMessage(str(score), [SCREEN_WIDTH//2 - 20, SCREEN_HEIGHT//2 + 100], "red", 35, True)
                displayMessage("time:", [SCREEN_WIDTH//2 + 80, SCREEN_HEIGHT//2 + 100], "red", 35, True)
                displayMessage(str(time_final), [SCREEN_WIDTH//2 + 150, SCREEN_HEIGHT//2 + 100], "red", 35, True)

                # typing input

                for E in events:
                    if typing and E.type == pygame.KEYDOWN:
                        if E.key == pygame.K_BACKSPACE:
                            name_buffer = name_buffer[:-1]
                        elif E.key == pygame.K_RETURN:
                            if len(name_buffer) > 0:
                                score_holder = name_buffer
                                typing = False
                        elif len(name_buffer) < MAX_NAME:
                            if pygame.K_a <= E.key <= pygame.K_z:
                                name_buffer += chr(E.key).upper()

                if typing:
                    displayMessage("New High Score!", [SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 200], "green", 35, True)
                    displayMessage("Type your name below", [SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 240], "white", 25, True)
                    displayMessage(name_buffer, [SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 300], "yellow", 40, True)

                if keys[pygame.K_SPACE] and not typing:
                    menu = True; death = False

                # end of game

                pygame.display.update()
                clock.tick(30)
            break 

        if m_y >= SCREEN_HEIGHT - 50:
            score += 1
            points += 1
        else:
            newMeteor.append([m_x, m_y, frame])

    meteors = newMeteor

    clock.tick(30)
    pygame.display.update()
    
pygame.quit()
quit()

# features:
# - menu screen
# - random X value for meteors
# - animated meteors
# - death screen
# - animated charge bar
# - increasing difficulty
# - time and score trackers/displays
# - WASD dino movement
# - high score tracker
# - dino turns left or right based on key pressed
# - choose background for game on each menu
