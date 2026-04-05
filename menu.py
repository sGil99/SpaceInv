import os
import pygame
import pygame_menu
from pygame_menu.examples import create_example_window
from pygame_menu import themes
import pygame_menu.events
import savefile
import app
import config  # Assicurati di avere un file config.py per le variabili globali condivise

pygame.init()

# Costanti e dimensioni della finestra
FPS = 60
RESOLUTIONS = [
    ("800x600", (800,600)),
    ("1024x768", (1024,768)),
    ("1280x720", (1280, 720)),
    ("1920x1080", (1920, 1080))
]

# Definisci il percorso del font personalizzato


# Caricamento delle immagini e definizione del testo
PROJECT_ROOT = os.path.dirname(os.path.realpath(__file__))

BASE_DIR           = os.path.join(PROJECT_ROOT, "resours")
IMG_DIR            = os.path.join(BASE_DIR, "img")
BACKGROUND_PATH = os.path.join(IMG_DIR, "background_menu.png")

background_image = pygame_menu.BaseImage(image_path=BACKGROUND_PATH)

ICON_PATH = os.path.join(IMG_DIR, "ufo.png")
icon = pygame.image.load(ICON_PATH)

# Crea un oggetto font usando il file personalizzato
FONT_PATH          = os.path.join(BASE_DIR, "font")
FONT_CHOOSE        = os.path.join(FONT_PATH, "Pixeled.ttf")
font = pygame.font.Font(FONT_CHOOSE, 36)
text_surface = font.render("Space Invaders", True, (255, 255, 255))

def main_background() -> None:
    surface.fill((0, 0, 0))
    background_image.draw(surface)
    surface.blit(text_surface, (50, 20))
    pygame.display.set_icon(icon)

# Variabile globale per conservare l’input utente
username_input = None

def get_player_name():
    if username_input is not None:
        return username_input.get_value().strip() or "Anonimo"
    return "Anonimo"

def main() -> None:
    global username_input, surface, loading, update_loading

    surface = create_example_window('Space Invaders', (config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    clock = pygame.time.Clock()

    # Imposta il tema passando direttamente il percorso del font personalizzato
    theme_no_bg = pygame_menu.Theme(
        background_color=(0, 0, 0, 0),
        title=False,
        widget_font=FONT_CHOOSE,  # Specifica il percorso completo del file del font
        widget_font_size=20,
        widget_font_color=(215, 239, 230),
        widget_padding=10,
        widget_margin=(0, 20),
        widget_selection_effect=pygame_menu.widgets.NoneSelection()
    )

    menu_instance = pygame_menu.Menu(
        height=config.SCREEN_HEIGHT,
        title='',
        width=config.SCREEN_WIDTH,
        theme=theme_no_bg
    )

    # Inizializza il widget per l'input username
    username_input = menu_instance.add.text_input('Nome giocatore:', default='username')

    resolution_dropdown = menu_instance.add.dropselect(
        'Risoluzione: ',
        RESOLUTIONS,
        default=0,

        open_middle = True,

        dropdown_close_on_click = True
    )

    loading = pygame_menu.Menu('Loading the Game...', config.SCREEN_WIDTH, config.SCREEN_HEIGHT, theme=themes.THEME_DARK)
    loading.add.progress_bar("Progress", progressbar_id="1", default=0, width=300)
    update_loading = pygame.USEREVENT + 0

    def start_the_game():
        global surface, loading, update_loading

        # 1) registro il giocatore
        player_name = username_input.get_value().strip() or "Anonimo"
        pid = savefile.register_player(player_name)
        config.PLAYER_ID = pid

        # 2) prendo il valore dal dropselect
        val = resolution_dropdown.get_value()

        # 3) normalizzo val a una struttura uniforme (list -> primo elemento)
        if isinstance(val,(tuple, list)) and len(val) == 2 and isinstance(val[1], int):
            val = val[0]

        # 4) estraggo lo screen_w/screen_h a seconda del formato
        if (
            isinstance(val,(tuple, list))
            and len(val) == 2
            and isinstance(val[1], (tuple, list))
        ):
            # in rari casi get_value() restituisce l'indice
            _, (screen_w, screen_h) = val
        elif (
            isinstance(val, (tuple, list)) 
            and len(val) == 2 
            and all(isinstance(x, (int,float)) for x in val)
        ):
            # formato ("label", (w,h))
            screen_w, screen_h = val

        else:
            raise ValueError(f"Impossibile interpretare la risoluzione: {val!r}")

        # 5) salvo in config
        config.SCREEN_WIDTH  = screen_w
        config.SCREEN_HEIGHT = screen_h
        print(f"Debug: PLAYER_ID = {pid}, Risoluzione = {screen_w}×{screen_h}")

        # 6) ridimensiono la finestra
        surface = pygame.display.set_mode((screen_w, screen_h))
        pygame.display.set_caption("Space Invaders")
        pygame.display.set_icon(icon)

        # 7) ridimensiono/ricreo il loading menu
        if hasattr(loading, 'resize'):
            loading.resize(screen_w, screen_h)
        else:
            loading = pygame_menu.Menu(
                'Loading the Game...',
                screen_w, screen_h,
                theme=themes.THEME_DARK
            )
            loading.add.progress_bar("Progress", progressbar_id="1",
                                    default=0, width=300)

        # 8) apro il loading e avvio il timer
        menu_instance._open(loading)
        pygame.time.set_timer(update_loading, 30)

        return player_name

    menu_instance.add.button('Play', start_the_game)
    menu_instance.add.button('Quit', pygame_menu.events.EXIT)


    while True:
        events = pygame.event.get()
        main_background()

        for event in events:
            if event.type == update_loading:
                progress = loading.get_widget("1")
                progress.set_value(progress.get_value() + 1)
                if progress.get_value() >= 100:
                    pygame.time.set_timer(update_loading, 0)
                    progress.set_value(0)
                    print("Debug: config.PLAYER_ID in menu =", config.PLAYER_ID)
                    app.main(config.SCREEN_WIDTH, config.SCREEN_HEIGHT)  # Avvia il gioco; app.py leggerà config.PLAYER_ID
                    pygame.quit()
                    exit()
            if event.type == pygame.QUIT:
                exit()

        if menu_instance.is_enabled():
            menu_instance.update(events)
            menu_instance.draw(surface)
        pygame.display.update()
        clock.tick(FPS)

if __name__ == '__main__':
    main()
