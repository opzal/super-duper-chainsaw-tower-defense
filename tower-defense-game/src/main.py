import pygame

from game.game import Game
from settings import FPS, MAX_DT, SCREEN_WIDTH, SCREEN_HEIGHT

# Tower Defense - oleadas infinitas
# Bucle principal: eventos -> actualizar -> dibujar. Toda la lógica vive en game/.


def main():
    pygame.init()
    pantalla = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Tower Defense - Oleadas infinitas")
    reloj = pygame.time.Clock()

    juego = Game(pantalla)

    jugando = True
    while jugando:
        # Segundos desde el último fotograma (limitado para evitar saltos)
        dt = min(reloj.tick(FPS) / 1000, MAX_DT)

        # 1. Eventos: ¿qué ha hecho el jugador?
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                jugando = False
            else:
                juego.handle_event(evento)

        # 2. Actualizar: mover enemigos, disparar, oleadas
        juego.update(dt)

        # 3. Dibujar: pintar todo de nuevo
        juego.draw()
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
