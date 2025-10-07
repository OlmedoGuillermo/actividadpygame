import pygame
import random
import sys
import math

# Inicializar Pygame
pygame.init()

# === Constantes ===
ANCHO, ALTO = 1000, 700
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
ROJO = (220, 20, 60)
VERDE = (34, 139, 34)
GRIS_OSCURO = (40, 40, 40)
GRIS_CLARO = (200, 200, 200)
AZUL_SUAVE = (100, 150, 255)
DORADO = (255, 215, 0)

# === Configuración de pantalla ===
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Ruleta: Eventos y Probabilidades")

# === Fuentes ===
fuente_peq = pygame.font.SysFont("Arial", 20)
fuente_med = pygame.font.SysFont("Arial", 24)
fuente_grande = pygame.font.SysFont("Arial", 48, bold=True)
fuente_titulo = pygame.font.SysFont("Arial", 40, bold=True)

# === Ruleta europea ===
ROJOS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
NEGROS = set(range(1, 37)) - ROJOS

# Orden de números en la ruleta (europea estándar)
ORDEN_RULETA = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10,
                5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26]

# === Estado del juego ===
historial = []
en_animacion = False
angulo_ruleta = 0
velocidad_ruleta = 0
resultado_final = None
eleccion_jugador = None
ganador = None
temporizador_animacion = 0
duracion_animacion = 3000  # milisegundos

# === Probabilidades teóricas (a priori) ===
P_ROJO_TEORICA = 18 / 37
P_NEGRO_TEORICA = 18 / 37

# === Funciones auxiliares ===
def color_de_numero(n):
    if n == 0:
        return "verde"
    elif n in ROJOS:
        return "rojo"
    else:
        return "negro"

def dibujar_boton(texto, x, y, ancho, alto, color_fondo, color_texto):
    pygame.draw.rect(pantalla, color_fondo, (x, y, ancho, alto), border_radius=12)
    pygame.draw.rect(pantalla, GRIS_OSCURO, (x, y, ancho, alto), 3, border_radius=12)
    superficie_texto = fuente_med.render(texto, True, color_texto)
    pantalla.blit(superficie_texto, (x + ancho//2 - superficie_texto.get_width()//2,
                                     y + alto//2 - superficie_texto.get_height()//2))

def dibujar_caja_info(x, y, ancho, alto, titulo, contenido, color_borde):
    # Fondo de la caja
    pygame.draw.rect(pantalla, BLANCO, (x, y, ancho, alto), border_radius=10)
    pygame.draw.rect(pantalla, color_borde, (x, y, ancho, alto), 3, border_radius=10)
    
    # Título
    texto_titulo = fuente_med.render(titulo, True, GRIS_OSCURO)
    pantalla.blit(texto_titulo, (x + 10, y + 8))
    
    # Contenido
    y_offset = y + 40
    for linea in contenido:
        texto = fuente_peq.render(linea, True, NEGRO)
        pantalla.blit(texto, (x + 10, y_offset))
        y_offset += 25

def dibujar_ruleta(centro_x, centro_y, radio, angulo):
    # Dibujar sectores de la ruleta
    num_sectores = len(ORDEN_RULETA)
    angulo_sector = 360 / num_sectores
    
    for i, numero in enumerate(ORDEN_RULETA):
        angulo_inicio = (angulo + i * angulo_sector) % 360
        angulo_fin = angulo_inicio + angulo_sector
        
        # Determinar color del sector
        if numero == 0:
            color_sector = VERDE
        elif numero in ROJOS:
            color_sector = ROJO
        else:
            color_sector = NEGRO
        
        # Dibujar sector
        puntos = [centro_x, centro_y]
        for a in range(int(angulo_inicio), int(angulo_fin) + 1, 2):
            rad = math.radians(a)
            x = centro_x + radio * math.cos(rad)
            y = centro_y + radio * math.sin(rad)
            puntos.extend([x, y])
        
        if len(puntos) > 4:
            puntos_pares = [(puntos[i], puntos[i+1]) for i in range(0, len(puntos), 2)]
            pygame.draw.polygon(pantalla, color_sector, puntos_pares)
    
    # Borde dorado de la ruleta
    pygame.draw.circle(pantalla, DORADO, (centro_x, centro_y), radio, 5)
    pygame.draw.circle(pantalla, GRIS_OSCURO, (centro_x, centro_y), radio - 5, 2)
    
    # Centro de la ruleta
    pygame.draw.circle(pantalla, DORADO, (centro_x, centro_y), 25)
    pygame.draw.circle(pantalla, GRIS_OSCURO, (centro_x, centro_y), 25, 3)
    
    # Indicador en la parte superior
    pygame.draw.polygon(pantalla, DORADO, [
        (centro_x, centro_y - radio - 20),
        (centro_x - 15, centro_y - radio - 5),
        (centro_x + 15, centro_y - radio - 5)
    ])
    pygame.draw.polygon(pantalla, NEGRO, [
        (centro_x, centro_y - radio - 20),
        (centro_x - 15, centro_y - radio - 5),
        (centro_x + 15, centro_y - radio - 5)
    ], 2)

def obtener_numero_en_indicador(angulo):
    # Calcular qué número está en el indicador (arriba)
    angulo_normalizado = angulo % 360
    num_sectores = len(ORDEN_RULETA)
    angulo_sector = 360 / num_sectores
    
    # El indicador apunta hacia arriba (270 grados en coordenadas de pantalla)
    indice = int((360 - angulo_normalizado) / angulo_sector) % num_sectores
    return ORDEN_RULETA[indice]

# === Bucle principal ===
reloj = pygame.time.Clock()
ejecutando = True

while ejecutando:
    tiempo_actual = pygame.time.get_ticks()
    dt = reloj.get_time() / 1000.0  # Delta time en segundos
    
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False

        if not en_animacion and evento.type == pygame.MOUSEBUTTONDOWN:
            x, y = evento.pos
            # Botón ROJO
            if 100 <= x <= 280 and 600 <= y <= 660:
                eleccion_jugador = "rojo"
                en_animacion = True
                resultado_final = random.randint(0, 36)
                temporizador_animacion = tiempo_actual
                velocidad_ruleta = 20 + random.uniform(5, 10)  # Velocidad inicial aleatoria
                ganador = None
            # Botón NEGRO
            elif 320 <= x <= 500 and 600 <= y <= 660:
                eleccion_jugador = "negro"
                en_animacion = True
                resultado_final = random.randint(0, 36)
                temporizador_animacion = tiempo_actual
                velocidad_ruleta = 20 + random.uniform(5, 10)
                ganador = None

    # === Lógica de animación ===
    if en_animacion:
        tiempo_transcurrido = tiempo_actual - temporizador_animacion
        
        if tiempo_transcurrido < duracion_animacion:
            # Desaceleración gradual
            progreso = tiempo_transcurrido / duracion_animacion
            velocidad_ruleta = velocidad_ruleta * (1 - progreso * 0.05)
            angulo_ruleta += velocidad_ruleta
            
            # Asegurar que termine en el número correcto
            if progreso > 0.9:
                # Últimos 10% del tiempo: ajustar hacia el resultado
                indice_objetivo = ORDEN_RULETA.index(resultado_final)
                angulo_objetivo = (360 - (indice_objetivo * (360 / len(ORDEN_RULETA)))) % 360
                angulo_ruleta = angulo_ruleta * 0.9 + angulo_objetivo * 0.1
        else:
            # Animación terminada - fijar en el resultado
            indice_final = ORDEN_RULETA.index(resultado_final)
            angulo_ruleta = (360 - (indice_final * (360 / len(ORDEN_RULETA)))) % 360
            en_animacion = False
            color_res = color_de_numero(resultado_final)
            historial.append(color_res)
            if eleccion_jugador == color_res:
                ganador = True
            else:
                ganador = False

    # === Dibujar todo ===
    pantalla.fill(GRIS_CLARO)

    # Título
    titulo = fuente_titulo.render("Ruleta de Probabilidades", True, GRIS_OSCURO)
    pantalla.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 15))

    # === Panel izquierdo: Probabilidades ===
    contenido_prob = [
        f"ROJO: {P_ROJO_TEORICA:.2%}",
        f"NEGRO: {P_NEGRO_TEORICA:.2%}",
        f"VERDE (0): {1/37:.2%}"
    ]
    dibujar_caja_info(20, 70, 280, 120, "Probabilidad a priori", contenido_prob, AZUL_SUAVE)

    # Frecuencia observada
    if historial:
        total = len(historial)
        freq_rojo = historial.count("rojo") / total
        freq_negro = historial.count("negro") / total
        freq_verde = historial.count("verde") / total
        contenido_freq = [
            f"ROJO: {freq_rojo:.2%}",
            f"NEGRO: {freq_negro:.2%}",
            f"VERDE: {freq_verde:.2%}",
            f"Total jugadas: {total}"
        ]
        dibujar_caja_info(20, 210, 280, 140, "Frecuencia observada", contenido_freq, VERDE)

        # Últimos resultados
        ultimos = [c[0].upper() for c in historial[-10:]]
        contenido_hist = [', '.join(ultimos)]
        dibujar_caja_info(20, 370, 280, 70, "Últimos resultados", contenido_hist, GRIS_OSCURO)

    # === Ruleta en el centro ===
    centro_ruleta_x = ANCHO // 2 + 50
    centro_ruleta_y = 320
    dibujar_ruleta(centro_ruleta_x, centro_ruleta_y, 180, angulo_ruleta)
    
    # Mostrar número actual bajo el indicador
    numero_actual = obtener_numero_en_indicador(angulo_ruleta)
    color_actual = color_de_numero(numero_actual)
    if color_actual == "rojo":
        color_texto_num = ROJO
    elif color_actual == "negro":
        color_texto_num = NEGRO
    else:
        color_texto_num = VERDE
    
    texto_numero = fuente_grande.render(str(numero_actual), True, color_texto_num)
    pantalla.blit(texto_numero, (centro_ruleta_x - texto_numero.get_width()//2, 
                                  centro_ruleta_y - texto_numero.get_height()//2))

    # === Panel derecho: Información adicional ===
    info_contenido = [
        "Elige ROJO o NEGRO",
        "y observa cómo tus",
        "creencias (probabilidad",
        "subjetiva) se actualizan",
        "con la evidencia."
    ]
    dibujar_caja_info(700, 70, 280, 160, "¿Cómo jugar?", info_contenido, ROJO)

    # === Botones ===
    dibujar_boton("Elegir a ROJO", 100, 600, 180, 60, ROJO, BLANCO)
    dibujar_boton("ELegir a NEGRO", 320, 600, 180, 60, NEGRO, BLANCO)

    # === Resultado ===
    if ganador is True:
        mensaje = fuente_grande.render("¡GANASTE!", True, VERDE)
        pantalla.blit(mensaje, (ANCHO // 2 - mensaje.get_width() // 2, 550))
    elif ganador is False:
        mensaje = fuente_grande.render("Perdiste", True, ROJO)
        pantalla.blit(mensaje, (ANCHO // 2 - mensaje.get_width() // 2, 550))

    # === Nota final ===
    if eleccion_jugador and not en_animacion:
        nota = fuente_peq.render(
            f"Elegiste: {eleccion_jugador.upper()} | Resultado: {color_de_numero(resultado_final).upper()}",
            True, GRIS_OSCURO
        )
        pantalla.blit(nota, (ANCHO // 2 - nota.get_width() // 2, 520))

    pygame.display.flip()
    reloj.tick(60)

pygame.quit()
sys.exit()