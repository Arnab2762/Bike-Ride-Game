import sys
import random
import pygame

pygame.init()

# ---------- Setup ----------
W, H = 600, 700
LANES = [200, 300, 400]            # x-centre of each lane
GRASS = (46, 125, 70)
ROAD = (52, 56, 64)
WHITE = (240, 240, 240)
YELLOW = (255, 200, 40)
CARS = [(220, 70, 70), (170, 90, 210), (70, 130, 230)]

screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Bike Ride")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 30, bold=True)


def box(color, x, y, w, h, r=6):
    pygame.draw.rect(screen, color, (x, y, w, h), 0, r)


def draw_bike(x, y):
    box((25, 25, 30), x - 6, y - 36, 12, 72, 5)       # tyres / body
    box((255, 200, 40), x - 10, y - 14, 20, 28, 6)    # rider
    box((240, 240, 240), x - 18, y - 22, 36, 5, 2)    # handlebar
    pygame.draw.circle(screen, (255, 200, 40), (x, y - 20), 8)


def draw_car(x, y, color):
    box((20, 20, 24), x - 28, y - 46, 56, 92, 10)     # shadow / outline
    box(color, x - 24, y - 44, 48, 88, 10)            # body
    box((200, 225, 245), x - 18, y - 24, 36, 18, 4)   # windshield
    box((200, 225, 245), x - 18, y + 8, 36, 14, 4)    # rear window


def draw_tree(x, y):
    pygame.draw.circle(screen, (30, 100, 55), (x, y), 24)
    pygame.draw.circle(screen, (38, 115, 62), (x - 4, y - 4), 16)


def reset():
    return {
        "lane": 1, "speed": 6, "score": 0, "road": 0,
        "cars": [], "coins": [], "frame": 0, "over": False,
    }


def main():
    g = reset()
    while True:
        clock.tick(30)

        # ---------- Input ----------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if g["over"]:
                    if event.key == pygame.K_r:
                        g = reset()
                    continue
                if event.key in (pygame.K_LEFT, pygame.K_a) and g["lane"] > 0:
                    g["lane"] -= 1
                elif event.key in (pygame.K_RIGHT, pygame.K_d) and g["lane"] < 2:
                    g["lane"] += 1
                elif event.key in (pygame.K_UP, pygame.K_w):
                    g["speed"] = min(g["speed"] + 2, 17)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    g["speed"] = max(g["speed"] - 2, 4)

        if not g["over"]:
            g["frame"] += 1
            g["road"] = (g["road"] + g["speed"]) % 100

            # Smooth bike movement toward the lane
            target = LANES[g["lane"]]
            g["bx"] = g.get("bx", target)
            g["bx"] += (target - g["bx"]) * 0.4

            # ---------- Spawn ----------
            if g["frame"] % 32 == 0:
                a, b = random.sample(range(3), 2)
                g["cars"].append([LANES[a], -80, random.choice(CARS)])
                g["coins"].append([LANES[b], -80])

            # ---------- Update ----------
            for coin in g["coins"][:]:
                coin[1] += g["speed"]
                if abs(coin[0] - g["bx"]) < 40 and abs(coin[1] - 590) < 50:
                    g["coins"].remove(coin)
                    g["score"] += 10
                elif coin[1] > H + 30:
                    g["coins"].remove(coin)

            for car in g["cars"][:]:
                car[1] += g["speed"] * 0.6          # cars move slower than you
                if abs(car[0] - g["bx"]) < 44 and abs(car[1] - 590) < 80:
                    g["over"] = True
                elif car[1] > H + 80:
                    g["cars"].remove(car)

        # ---------- Draw ----------
        screen.fill(GRASS)
        box(ROAD, 150, 0, 300, H, 0)
        box(WHITE, 146, 0, 5, H, 0)
        box(WHITE, 449, 0, 5, H, 0)
        for y in range(-100, H, 100):                       # dashed lane lines
            for lx in (250, 350):
                box(WHITE, lx - 3, y + g["road"], 6, 50, 2)
        for ty in range(-100, H + 100, 140):                # trees
            ty = ty + (g["road"] * 1.0) % 140
            for tx in (60, 540):
                draw_tree(tx, int(ty))

        for coin in g["coins"]:
            pygame.draw.circle(screen, YELLOW, (coin[0], coin[1]), 14)
            pygame.draw.circle(screen, (200, 150, 20), (coin[0], coin[1]), 14, 3)

        for car in g["cars"]:
            draw_car(car[0], int(car[1]), car[2])

        draw_bike(int(g.get("bx", LANES[1])), 590)

        info = f"Score {g['score']}   Speed {g['speed'] * 8} km/h"
        screen.blit(font.render(info, True, WHITE), (14, 14))

        if g["over"]:
            msg = font.render("GAME OVER", True, YELLOW)
            sub = font.render("Press R to restart", True, WHITE)
            screen.blit(msg, msg.get_rect(center=(W // 2, 300)))
            screen.blit(sub, sub.get_rect(center=(W // 2, 345)))

        pygame.display.flip()


if __name__ == "__main__":
    main()
