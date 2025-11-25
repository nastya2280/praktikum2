import json
import pygame
import math
import random

# импортирование файла json
with open("parameters.json", "r", encoding="utf-8") as f:
    model = json.load(f)

# window parameters
width = model["window"]["width"]
height = model["window"]["height"]
bg_color = tuple(model["window"]["background_color"])
FPS = model["window"]["fps"]

# planet parameters
mass = model["planet"]["mass"]
planet_radius = model["planet"]["radius"]
planet_color = tuple(model["planet"]["color"])

# moons
count = model["moons"]["count"]
min_dist = model["moons"]["min_dist"]
max_dist = model["moons"]["max_dist"]
min_radius = model["moons"]["min_radius"]
max_radius = model["moons"]["max_radius"]
moon_color = tuple(model["moons"]["color"])

# physical parameters
G = model["physics"]["G"]

# импортация модуля и задание базы
pygame.init()
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Gravitation")
clock = pygame.time.Clock()

class Planet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = planet_radius
        self.color = planet_color
        self.mass = mass
    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

class Moon:
    def __init__(self, x, y, vx, vy, radius):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = radius
        self.color = moon_color
        self.trail = []
    def update(self, planet, dt):
        # вычисляем горизонтальное и вертикальное смещение (offset) спутника
        # показывают направление силы притяжения
        dx = planet.x - self.x
        dy = planet.y - self.y
        r_sq = dx**2 + dy**2 # находим расстояние между спутником и планетой
        if r_sq < 1: # проверка чтобы не было очень близко
            r_sq = 1
        r = math.sqrt(r_sq)

        # а = G*M / r^2 закон ньютона
        a_mag = G * planet.mass / r_sq # сила гравитации
        # насколько сильно планета притягивает луну
        # ускорение по горизонтали и вертикали
        # dx/r - показывает направление силы
        # насколько тянем влево/вправо
        ax = a_mag * dx / r
        ay = a_mag * dy / r

        # обновляем скорости спутника по формуле
        # vx, vy - текущие скорости спутника
        # ускорение = изменение скорости / время
        self.vx += ax*dt
        self.vy += ay*dt
        # обновляем позицию спутника
        self.x += self.vx*dt
        self.y += self.vy*dt

        # добавляем новые точки в трейл для отрисовки
        self.trail.append((int(self.x), int(self.y)))
        if len(self.trail) > 50:  # длина хвоста
            self.trail.pop(0) # удаляем самую старую точку

    def draw_trail(self, screen):
        if len(self.trail) > 2:
            pygame.draw.lines(screen, (200, 200, 200), False, self.trail, 2)
            # False - не замыкаем нашу линию
    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

# делаем нашу планету и спутники
planet = Planet(width//2, height//2)
moons = []
for i in range(count):
    angle = random.uniform(0, 2 * math.pi) #  определяем в каком углу от планеты появится спутник
    dist = random.uniform(min_dist, max_dist)
    # вычисляем координаты на окружности прибавляем к координатам планеты
    x = planet.x + dist * math.cos(angle)
    y = planet.y + dist * math.sin(angle)
    # евклидово расстояние между спутником и планетой
    # радиус орбиты для новой луны
    r = math.hypot(x - planet.x, y - planet.y)
    # V circ = sqrt(GM/r)
    circular_speed = math.sqrt(G * planet.mass / r)
    speed = circular_speed * random.uniform(0.85, 1.25)  # от 65% до 125%
    # показывает насколько точно движется вправо/влево и вверх/вниз
    vx = -speed * math.sin(angle)
    vy =  speed * math.cos(angle)

    radius = random.uniform(min_radius, max_radius)
    new_moon = Moon(x, y, vx, vy, radius)
    moons.append(new_moon)

class Simulation:
    def __init__(self, screen, bg_color, moons, planet):
        self.running = True
        self.screen = screen
        self.bg_color = bg_color
        self.moons = moons
        self.planet = planet
        self.show_trails = True

    def spawn_moon(self, x, y):
        """Создание новой луны по клику мышки"""
        # задаем векторы от планеты к точке клика и задаем радиус орбиты
        dx = x - self.planet.x
        dy = y - self.planet.y
        r = math.hypot(dx, dy)

        # вычисляем скорость для орбиты
        circular_speed = math.sqrt(G * self.planet.mass / r)
        # угол для направления скорости луны
        angle = math.atan2(dy, dx)

        # задаем vx vy для того чтоб показать насколько двигается по осям
        vx = -circular_speed * math.sin(angle)
        vy = circular_speed * math.cos(angle)

        m = Moon(x, y, vx, vy, radius=random.randint(min_radius, max_radius))
        self.moons.append(m)

    def clear_moons(self):
        """Удаление всех спутников"""
        self.moons.clear()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            # создаём новый спутник по клику
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                self.spawn_moon(mx, my)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_c:
                    self.planet.color = (
                        random.randint(50, 255),
                        random.randint(50, 255),
                        random.randint(50, 255),
                    )
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.show_trails = not self.show_trails

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_x:
                    self.clear_moons()


    def update(self, dt):
        """ обновляем позиуии и скорости лун"""
        for moon in self.moons:
            moon.update(self.planet, dt)
    def draw(self):
        self.screen.fill(self.bg_color)
        if self.show_trails:
            for moon in self.moons:
                moon.draw_trail(self.screen)
        self.planet.draw(self.screen)
        for moon in self.moons:
            moon.draw(self.screen)
        pygame.display.flip() # обновляем экран

simulation = Simulation(screen, bg_color, moons, planet)
if __name__ == "__main__":
    while simulation.running:
        dt = clock.tick(FPS) * 0.001
        simulation.handle_events()
        simulation.update(dt)
        simulation.draw()


