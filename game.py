import pygame
import random
import os
import sys

# Inicializar Pygame
pygame.init()
pygame.mixer.init()

# ============================================================================
# CONSTANTES DEL JUEGO (AJUSTABLES PARA DIFICULTAD)
# ============================================================================

# Configuración de pantalla
ANCHO = 800
ALTO = 600
FPS = 60

# Colores (RGB)
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
ROJO = (255, 50, 50)
VERDE = (50, 255, 100)
AZUL = (50, 150, 255)
AMARILLO = (255, 255, 0)

# Velocidades (ajustables para dificultad)
VELOCIDAD_JUGADOR = 7
VELOCIDAD_ENEMIGO = 3
VELOCIDAD_BALA = 10

# Configuración de juego (ajustables para dificultad)
VIDAS_INICIALES = 3
TIEMPO_ENTRE_DISPAROS = 300  # milisegundos
PROBABILIDAD_ENEMIGO = 0.02  # 2% de probabilidad por frame
PUNTOS_POR_ENEMIGO = 100

# Rutas de assets (MODIFICAR SEGÚN TUS ARCHIVOS)
# Asegúrate de colocar tus imágenes en la carpeta assets/imagenes/
# y tus sonidos en assets/sonidos/
RUTA_IMAGEN_JUGADOR = "assets/imagenes/jugador.png"
RUTA_IMAGEN_ENEMIGO = "assets/imagenes/enemigo.png"
RUTA_IMAGEN_FONDO = "assets/images/background.png"
RUTA_IMAGEN_BALA = "assets/imagenes/bala.png"
RUTA_SONIDO_DISPARO = "assets/sonidos/disparo.wav"
RUTA_SONIDO_EXPLOSION = "assets/sonidos/explosion.wav"
RUTA_MUSICA_FONDO = "assets/sonidos/musica_fondo.mp3"

# ============================================================================
# CLASES DEL JUEGO
# ============================================================================

class Jugador(pygame.sprite.Sprite):
    """Clase que representa la nave del jugador"""
    
    def __init__(self):
        super().__init__()
        
        # Cargar imagen del jugador
        try:
            self.image = pygame.image.load(RUTA_IMAGEN_JUGADOR).convert_alpha()
        except:
            # Si no encuentra la imagen, crear una nave simple
            self.image = pygame.Surface((50, 40))
            self.image.fill(AZUL)
            pygame.draw.polygon(self.image, BLANCO, [(25, 0), (0, 40), (50, 40)])
        
        self.rect = self.image.get_rect()
        self.rect.centerx = ANCHO // 2
        self.rect.bottom = ALTO - 20
        
        self.velocidad_x = 0
        self.velocidad_y = 0
        self.vidas = VIDAS_INICIALES
        self.puntos = 0
        self.ultimo_disparo = 0  # Tiempo del último disparo
        
    def update(self):
        """Actualizar posición del jugador"""
        # Mover según teclas presionadas
        self.rect.x += self.velocidad_x
        self.rect.y += self.velocidad_y
        
        # Mantener dentro de pantalla (horizontal)
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > ANCHO:
            self.rect.right = ANCHO
            
        # Mantener dentro de pantalla (vertical) - opcional
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > ALTO:
            self.rect.bottom = ALTO
    
    def mover(self, dx, dy):
        """Establecer velocidad de movimiento"""
        self.velocidad_x = dx * VELOCIDAD_JUGADOR
        self.velocidad_y = dy * VELOCIDAD_JUGADOR
    
    def disparar(self, grupo_balas, tiempo_actual):
        """Crear una nueva bala si ha pasado el tiempo suficiente"""
        if tiempo_actual - self.ultimo_disparo > TIEMPO_ENTRE_DISPAROS:
            bala = Bala(self.rect.centerx, self.rect.top)
            grupo_balas.add(bala)
            self.ultimo_disparo = tiempo_actual
            return True
        return False
    
    def perder_vida(self):
        """Restar una vida al jugador"""
        self.vidas -= 1
        return self.vidas <= 0  # Devuelve True si el jugador murió
    
    def dibujar_barra_vida(self, pantalla):
        """Dibujar una barra de vida en la parte superior"""
        ancho_barra = 100
        alto_barra = 10
        x = 10
        y = 10
        
        # Fondo de la barra (vida perdida)
        pygame.draw.rect(pantalla, ROJO, (x, y, ancho_barra, alto_barra))
        
        # Vida actual
        vida_actual = (self.vidas / VIDAS_INICIALES) * ancho_barra
        pygame.draw.rect(pantalla, VERDE, (x, y, vida_actual, alto_barra))
        
        # Borde
        pygame.draw.rect(pantalla, BLANCO, (x, y, ancho_barra, alto_barra), 2)


class Enemigo(pygame.sprite.Sprite):
    """Clase que representa una nave enemiga"""
    
    def __init__(self):
        super().__init__()
        
        # Cargar imagen del enemigo
        try:
            self.image = pygame.image.load(RUTA_IMAGEN_ENEMIGO).convert_alpha()
        except:
            # Si no encuentra la imagen, crear un enemigo simple
            self.image = pygame.Surface((40, 40))
            self.image.fill(ROJO)
            pygame.draw.polygon(self.image, BLANCO, [(20, 40), (0, 0), (40, 0)])
        
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, ANCHO - self.rect.width)
        self.rect.y = random.randint(-100, -40)
        
        # Velocidad aleatoria para variedad
        self.velocidad_y = random.randint(VELOCIDAD_ENEMIGO, VELOCIDAD_ENEMIGO + 3)
        self.velocidad_x = random.uniform(-1, 1)  # Movimiento lateral leve
        
        # Puntos que da al ser destruido
        self.puntos = PUNTOS_POR_ENEMIGO
    
    def update(self):
        """Actualizar posición del enemigo"""
        self.rect.y += self.velocidad_y
        self.rect.x += self.velocidad_x
        
        # Si sale por la parte inferior, eliminarlo
        if self.rect.top > ALTO:
            self.kill()
            return True  # El enemigo llegó al final
        return False
    
    def dibujar(self, pantalla):
        """Dibujar el enemigo"""
        pantalla.blit(self.image, self.rect)


class Bala(pygame.sprite.Sprite):
    """Clase que representa un proyectil del jugador"""
    
    def __init__(self, x, y):
        super().__init__()
        
        # Cargar imagen de la bala
        try:
            self.image = pygame.image.load(RUTA_IMAGEN_BALA).convert_alpha()
        except:
            # Si no encuentra la imagen, crear una bala simple
            self.image = pygame.Surface((5, 15))
            self.image.fill(AMARILLO)
        
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        
        self.velocidad_y = -VELOCIDAD_BALA  # Se mueve hacia arriba
    
    def update(self):
        """Actualizar posición de la bala"""
        self.rect.y += self.velocidad_y
        
        # Eliminar si sale de la pantalla
        if self.rect.bottom < 0:
            self.kill()
    
    def dibujar(self, pantalla):
        """Dibujar la bala"""
        pantalla.blit(self.image, self.rect)


# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================

def cargar_fondo():
    """Cargar y escalar la imagen de fondo"""
    try:
        fondo = pygame.image.load(RUTA_IMAGEN_FONDO).convert()
    except:
        # Si no encuentra la imagen, crear un fondo de espacio simple
        fondo = pygame.Surface((ANCHO, ALTO))
        fondo.fill(NEGRO)
        # Añadir estrellas aleatorias
        for _ in range(100):
            x = random.randint(0, ANCHO)
            y = random.randint(0, ALTO)
            radio = random.randint(1, 2)
            pygame.draw.circle(fondo, BLANCO, (x, y), radio)
    
    # Escalar al tamaño de la pantalla
    fondo = pygame.transform.scale(fondo, (ANCHO, ALTO))
    return fondo


def cargar_sonidos():
    """Cargar todos los sonidos del juego"""
    sonidos = {}
    
    try:
        sonidos["disparo"] = pygame.mixer.Sound(RUTA_SONIDO_DISPARO)
        sonidos["disparo"].set_volume(0.5)
    except:
        sonidos["disparo"] = None
        print("ADVERTENCIA: No se encontró sonido de disparo")
    
    try:
        sonidos["explosion"] = pygame.mixer.Sound(RUTA_SONIDO_EXPLOSION)
        sonidos["explosion"].set_volume(0.6)
    except:
        sonidos["explosion"] = None
        print("ADVERTENCIA: No se encontró sonido de explosión")
    
    # Música de fondo (opcional)
    try:
        pygame.mixer.music.load(RUTA_MUSICA_FONDO)
        sonidos["musica"] = True
    except:
        sonidos["musica"] = False
        print("ADVERTENCIA: No se encontró música de fondo")
    
    return sonidos


def mostrar_texto(pantalla, texto, tamaño, x, y, color=BLANCO, centrado=False):
    """Mostrar texto en la pantalla"""
    fuente = pygame.font.SysFont(None, tamaño)
    texto_surface = fuente.render(texto, True, color)
    texto_rect = texto_surface.get_rect()
    
    if centrado:
        texto_rect.center = (x, y)
    else:
        texto_rect.topleft = (x, y)
    
    pantalla.blit(texto_surface, texto_rect)
    return texto_rect


def pantalla_inicio(pantalla, fondo):
    """Mostrar pantalla de inicio"""
    ejecutando = True
    
    while ejecutando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN:
                    return True  # Comenzar juego
                if evento.key == pygame.K_ESCAPE:
                    return False  # Salir
        
        # Dibujar fondo
        pantalla.blit(fondo, (0, 0))
        
        # Título del juego
        mostrar_texto(pantalla, "INVASIÓN ESPACIAL", 74, ANCHO // 2, ALTO // 4, AZUL, True)
        
        # Instrucciones
        mostrar_texto(pantalla, "CONTROLES:", 36, ANCHO // 2, ALTO // 2, VERDE, True)
        mostrar_texto(pantalla, "Movimiento: FLECHAS o WASD", 30, ANCHO // 2, ALTO // 2 + 40, BLANCO, True)
        mostrar_texto(pantalla, "Disparar: ESPACIO", 30, ANCHO // 2, ALTO // 2 + 70, BLANCO, True)
        mostrar_texto(pantalla, "Silenciar sonido: M", 30, ANCHO // 2, ALTO // 2 + 100, BLANCO, True)
        
        # Instrucción para comenzar
        mostrar_texto(pantalla, "Presiona ENTER para comenzar", 36, ANCHO // 2, ALTO * 3 // 4, AMARILLO, True)
        mostrar_texto(pantalla, "Presiona ESC para salir", 30, ANCHO // 2, ALTO * 3 // 4 + 40, ROJO, True)
        
        pygame.display.flip()
        pygame.time.Clock().tick(FPS)


def pantalla_game_over(pantalla, fondo, puntaje):
    """Mostrar pantalla de Game Over"""
    ejecutando = True
    
    while ejecutando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN:
                    return True  # Reintentar
                if evento.key == pygame.K_ESCAPE:
                    return False  # Salir
        
        # Dibujar fondo
        pantalla.blit(fondo, (0, 0))
        
        # Título Game Over
        mostrar_texto(pantalla, "GAME OVER", 74, ANCHO // 2, ALTO // 4, ROJO, True)
        
        # Mostrar puntaje
        mostrar_texto(pantalla, f"Puntaje final: {puntaje}", 48, ANCHO // 2, ALTO // 2, AMARILLO, True)
        
        # Opciones
        mostrar_texto(pantalla, "Presiona ENTER para reintentar", 36, ANCHO // 2, ALTO * 3 // 4, VERDE, True)
        mostrar_texto(pantalla, "Presiona ESC para salir", 30, ANCHO // 2, ALTO * 3 // 4 + 40, BLANCO, True)
        
        pygame.display.flip()
        pygame.time.Clock().tick(FPS)


def juego_principal(pantalla, fondo, sonidos):
    """Bucle principal del juego"""
    # Crear grupos de sprites
    todos_los_sprites = pygame.sprite.Group()
    grupo_enemigos = pygame.sprite.Group()
    grupo_balas = pygame.sprite.Group()
    
    # Crear jugador
    jugador = Jugador()
    todos_los_sprites.add(jugador)
    
    # Variables del juego
    reloj = pygame.time.Clock()
    ejecutando = True
    sonido_activado = True
    tiempo_inicio = pygame.time.get_ticks()
    
    # Reproducir música de fondo si está disponible
    if sonidos.get("musica"):
        pygame.mixer.music.play(-1)  # -1 para bucle infinito
    
    while ejecutando:
        # Controlar FPS
        reloj.tick(FPS)
        tiempo_actual = pygame.time.get_ticks()
        
        # Manejo de eventos
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if evento.type == pygame.KEYDOWN:
                # Disparar
                if evento.key == pygame.K_SPACE:
                    if jugador.disparar(grupo_balas, tiempo_actual):
                        todos_los_sprites.add(grupo_balas)
                        # Reproducir sonido de disparo
                        if sonido_activado and sonidos["disparo"]:
                            sonidos["disparo"].play()
                
                # Silenciar sonido
                if evento.key == pygame.K_m:
                    sonido_activado = not sonido_activado
                    if sonido_activado:
                        pygame.mixer.unpause()
                    else:
                        pygame.mixer.pause()
        
        # Movimiento del jugador (teclas presionadas)
        teclas = pygame.key.get_pressed()
        dx = dy = 0
        
        # Movimiento horizontal
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            dx -= 1
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            dx += 1
        
        # Movimiento vertical (opcional)
        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            dy -= 1
        if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
            dy += 1
        
        jugador.mover(dx, dy)
        
        # Generar enemigos aleatoriamente
        if random.random() < PROBABILIDAD_ENEMIGO:
            enemigo = Enemigo()
            todos_los_sprites.add(enemigo)
            grupo_enemigos.add(enemigo)
        
        # Actualizar todos los sprites
        todos_los_sprites.update()
        
        # Comprobar si algún enemigo llegó al final
        for enemigo in grupo_enemigos:
            if enemigo.update():  # Devuelve True si llegó al final
                # El jugador pierde una vida
                if jugador.perder_vida():
                    # Game Over
                    if sonidos["musica"]:
                        pygame.mixer.music.stop()
                    return jugador.puntos
        
        # Colisiones: balas vs enemigos
        colisiones = pygame.sprite.groupcollide(grupo_balas, grupo_enemigos, True, True)
        for bala, enemigos_golpeados in colisiones.items():
            for enemigo in enemigos_golpeados:
                jugador.puntos += enemigo.puntos
                # Reproducir sonido de explosión
                if sonido_activado and sonidos["explosion"]:
                    sonidos["explosion"].play()
        
        # Colisiones: jugador vs enemigos (opcional)
        colisiones_jugador = pygame.sprite.spritecollide(jugador, grupo_enemigos, True)
        for enemigo in colisiones_jugador:
            # El jugador pierde una vida
            if jugador.perder_vida():
                # Game Over
                if sonidos["musica"]:
                    pygame.mixer.music.stop()
                return jugador.puntos
            # Reproducir sonido de explosión
            if sonido_activado and sonidos["explosion"]:
                sonidos["explosion"].play()
        
        # Dibujar todo
        pantalla.blit(fondo, (0, 0))
        todos_los_sprites.draw(pantalla)
        
        # Dibujar barra de vida
        jugador.dibujar_barra_vida(pantalla)
        
        # Mostrar puntaje
        mostrar_texto(pantalla, f"Puntaje: {jugador.puntos}", 36, 10, 30)
        
        # Mostrar vidas restantes
        mostrar_texto(pantalla, f"Vidas: {jugador.vidas}", 36, ANCHO - 150, 10)
        
        # Mostrar tiempo transcurrido
        tiempo_transcurrido = (tiempo_actual - tiempo_inicio) // 1000
        mostrar_texto(pantalla, f"Tiempo: {tiempo_transcurrido}s", 30, ANCHO - 150, 50)
        
        # Indicador de sonido
        estado_sonido = "SONIDO: ON" if sonido_activado else "SONIDO: OFF"
        color_sonido = VERDE if sonido_activado else ROJO
        mostrar_texto(pantalla, estado_sonido, 24, ANCHO - 150, 90, color_sonido)
        
        # Actualizar pantalla
        pygame.display.flip()
    
    return jugador.puntos


# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def main():
    """Función principal que ejecuta el juego"""
    # Crear ventana del juego
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Invasión Espacial - PyGame")
    icono = pygame.Surface((32, 32))
    icono.fill(AZUL)
    pygame.display.set_icon(icono)
    
    # Cargar recursos
    fondo = cargar_fondo()
    sonidos = cargar_sonidos()
    
    # Bucle principal del juego
    ejecutando = True
    
    while ejecutando:
        # Pantalla de inicio
        if not pantalla_inicio(pantalla, fondo):
            break  # Salir del juego
        
        # Juego principal
        puntaje_final = juego_principal(pantalla, fondo, sonidos)
        
        # Pantalla de Game Over
        if not pantalla_game_over(pantalla, fondo, puntaje_final):
            break  # Salir del juego
    
    # Salir del juego
    pygame.quit()
    sys.exit()


# ============================================================================
# INSTRUCCIONES DE EJECUCIÓN
# ============================================================================

"""
INSTRUCCIONES PARA EJECUTAR EL JUEGO:

1. INSTALACIÓN DE DEPENDENCIAS:
   - Asegúrate de tener Python instalado (versión 3.6 o superior)
   - Instala PyGame ejecutando en la terminal:
     pip install pygame

2. ESTRUCTURA DE CARPETAS:
   - Crea las siguientes carpetas en el mismo directorio que main.py:
     /assets/imagenes/
     /assets/sonidos/
   
   - Coloca tus archivos en las carpetas correspondientes:
     * assets/imagenes/jugador.png
     * assets/imagenes/enemigo.png
     * assets/imagenes/fondo.png
     * assets/imagenes/bala.png
     * assets/sonidos/disparo.wav
     * assets/sonidos/explosion.wav
     * assets/sonidos/musica_fondo.mp3 (opcional)

3. EJECUCIÓN EN VISUAL STUDIO CODE:
   - Abre la carpeta del proyecto en VS Code
   - Abre el archivo main.py
   - Presiona F5 o haz clic en "Run" > "Start Debugging"
   - También puedes ejecutar desde la terminal:
     python main.py

4. CONTROLES DEL JUEGO:
   - Movimiento: Flechas o WASD
   - Disparar: Barra espaciadora (SPACE)
   - Silenciar sonido: Tecla M
   - Salir: ESC en pantallas de inicio/game over

5. AJUSTES DE DIFICULTAD (MODIFICAR EN SECCIÓN CONSTANTES):
   - VELOCIDAD_JUGADOR: Aumentar para mayor movilidad
   - VELOCIDAD_ENEMIGO: Aumentar para enemigos más rápidos
   - PROBABILIDAD_ENEMIGO: Aumentar para más enemigos
   - VIDAS_INICIALES: Aumentar para hacerlo más fácil
   - TIEMPO_ENTRE_DISPAROS: Reducir para disparar más rápido
   - PUNTOS_POR_ENEMIGO: Aumentar para más puntos por enemigo

NOTA: Si no encuentras las imágenes o sonidos, el juego creará
versiones simples automáticamente para que puedas probarlo.
"""

# Punto de entrada del programa
if __name__ == "__main__":
    main()