# Tower Defense — oleadas infinitas

Prototipo en Pygame: coloca torres junto al camino para frenar oleadas de enemigos cada vez más grandes. Cada enemigo abatido da dinero para construir más torres. Si los enemigos llegan a la meta te quitan vida; cuando llega a 0 se acaba la partida.

## Instalación y ejecución
```
cd tower-defense-game
pip install -r requirements.txt
python src/main.py
```

## Controles
| Acción | Control |
|---|---|
| Elegir torre | Teclas `1`, `2`, `3` o clic en el panel inferior |
| Construir | Clic izquierdo en el mapa (fuera del camino y sin pisar otra torre) |
| Cancelar selección | `Esc` o clic derecho |
| Lanzar la siguiente oleada | `Espacio` (solo cuando no hay una en curso) |
| Velocidad x1 / x2 | `F` |
| Reiniciar tras perder | `R` |

Pasa el ratón por encima de una torre para ver su alcance.

## Gráficos
Todo se dibuja con `pygame.draw`, sin imágenes: césped con textura, camino con piedrecitas, portal de entrada y castillo en la meta. Las torres giran el cañón hacia su objetivo, los enemigos miran hacia donde van y se iluminan al recibir un disparo, al morir explotan en partículas y, si llegan al castillo, la pantalla destella en rojo.

## Reglas
- Empiezas con 100 de vida y 150 €.
- Oleada 1: 6 enemigos; cada oleada añade 2 más y los enemigos tienen un 12 % más de vida.
- Con cada oleada aumentan las probabilidades de enemigos rápidos y pesados.
- Limpiar una oleada da un bonus de 20 € + 5 € por número de oleada.

| Torre | Coste | Daño | Disparos/s | Alcance |
|---|---|---|---|---|
| Básica (amarilla) | 50 | 10 | 1 | 120 |
| Rápida (naranja) | 70 | 4 | 4 | 100 |
| Pesada (gris) | 120 | 40 | 0.5 | 160 |

| Enemigo | Vida base | Velocidad (px/s) | Daño a la base | Recompensa |
|---|---|---|---|---|
| Básico (rojo) | 30 | 80 | 5 | 10 |
| Pesado (azul) | 100 | 45 | 15 | 25 |
| Rápido (verde) | 15 | 140 | 3 | 8 |

Todos los valores de partida y de oleadas se ajustan en `src/settings.py`; los de cada torre y enemigo, en sus clases.

## Estructura
```
tower-defense-game
├── src
│   ├── main.py          # bucle principal: eventos -> actualizar -> dibujar
│   ├── settings.py      # pantalla, colores, camino y equilibrio de la partida
│   ├── game
│   │   ├── game.py      # Game: une jugador, oleadas y torres; HUD y colocación
│   │   ├── graphics.py  # terreno, portal, castillo, iconos y paneles (dibujados por código)
│   │   ├── effects.py   # partículas, textos flotantes y destello al perder vida
│   │   ├── enemy.py     # Enemy + BasicEnemy, HeavyEnemy, FastEnemy
│   │   ├── tower.py     # Tower + BasicTower, HeavyTower, FastTower
│   │   ├── player.py    # Player: vida y dinero
│   │   └── level.py     # Level: oleadas infinitas y aparición de enemigos
│   └── utils
│       └── helpers.py   # distancias (punto-punto y punto-camino), clamp, carga de imágenes
├── requirements.txt
└── README.md
```

## Ideas para siguientes versiones
- Vender y mejorar torres.
- Proyectiles visibles y daño en área para la torre pesada.
- Sprites y sonidos (carpeta `assets/`, rutas ya definidas en `settings.py`).
- Varios mapas.
