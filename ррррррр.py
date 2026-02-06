import tkinter as tk
from tkinter import messagebox
import threading
import random
import time
from tkinter import ttk

# Эмуляция Arduino (если библиотека pyfirmata не установлена)
arduino_connected = False
board = None

def simulate_arduino():
    """Функция для эмуляции подключения к Arduino"""
    global arduino_connected, board
    try:
        # Имитируем подключение
        print("Имитация подключения к Arduino...")
        board = {"digital": {3: None, 5: None}}
        arduino_connected = True
        return True
    except:
        arduino_connected = False
        return False

# Пытаемся подключиться к Arduino (или имитировать)
if not simulate_arduino():
    print("Режим эмуляции: Arduino не подключен")

click_count = 0  # Счетчик кликов
animation_active = False
active_leds = {}  # Словарь для отслеживания активных светодиодов

def set_led(pin_number, brightness):
    """Обновляем яркость LED (эмуляция или реальная)"""
    global active_leds
    
    # Если в режиме эмуляции, просто выводим в консоль
    if not arduino_connected:
        led_color = "синий" if pin_number == 3 else "красный"
        print(f"LED {led_color} (пин {pin_number}): яркость {brightness:.2f}")
        
        # Добавляем в активные светодиоды
        active_leds[pin_number] = {
            'brightness': brightness,
            'start_time': time.time()
        }
    else:
        # Реальный код для Arduino
        if board:
            board.digital[pin_number].write(brightness)
    
    # Обновляем визуальную индикацию
    update_led_indicator(pin_number, brightness)

def update_led_indicator(pin_number, brightness):
    """Обновляет визуальную индикацию светодиодов на экране"""
    led_color = "синий" if pin_number == 3 else "красный"
    color_code = "#3b82f6" if pin_number == 3 else "#ef4444"
    
    # Обновляем или создаем индикатор
    if pin_number == 3:
        if hasattr(win, 'blue_indicator'):
            win.blue_indicator.config(bg=color_code if brightness > 0 else "#1e1e2f")
    elif pin_number == 5:
        if hasattr(win, 'red_indicator'):
            win.red_indicator.config(bg=color_code if brightness > 0 else "#1e1e2f")

def run_led(pin_number, delay, brightness):
    """Запускаем управление светодиодом в отдельном потоке."""
    def task():
        # Включение LED
        set_led(pin_number, brightness)
        
        # Задержка
        time.sleep(delay)
        
        # Выключение LED
        set_led(pin_number, 0)
        
        # Удаляем из активных
        if pin_number in active_leds:
            del active_leds[pin_number]
        
        # Фокусируем кнопку обратно
        win.after(0, lambda: enable_button(pin_number))
    
    # Отключаем кнопку во время работы
    disable_button(pin_number)
    
    # Запускаем в отдельном потоке
    thread = threading.Thread(target=task, daemon=True)
    thread.start()

def disable_button(pin_number):
    """Отключает кнопку и запускает анимацию"""
    if pin_number == 3:
        blueBtn.config(state=tk.DISABLED)
        animate_button_click(blueBtn)
        blueBtn.config(text="⏳ BLUE...")
    elif pin_number == 5:
        redBtn.config(state=tk.DISABLED)
        animate_button_click(redBtn)
        redBtn.config(text="⏳ RED...")

def enable_button(pin_number):
    """Включает кнопку обратно"""
    if pin_number == 3:
        blueBtn.config(state=tk.NORMAL)
        blueBtn.config(text="BLUE LED")
        animate_button(blueBtn, "#3b82f6")
    elif pin_number == 5:
        redBtn.config(state=tk.NORMAL)
        redBtn.config(text="RED LED")
        animate_button(redBtn, "#ef4444")

def update_click_counter():
    """Обновляет счетчик кликов"""
    global click_count
    click_count += 1
    counter_label.config(text=f"Кликов: {click_count}")
    
    # Секретные эффекты
    if click_count == 10:
        secret_effect()
    elif click_count == 25:
        rainbow_effect()
    elif click_count % 50 == 0:
        celebration_effect()

def animate_button(button, original_color):
    """Анимация кнопки при наведении"""
    button.config(bg=original_color)

def animate_button_click(button):
    """Анимация при клике на кнопку"""
    original_color = button.cget("bg")
    colors = ["#ffffff", "#ffcc00", "#ff5555", original_color]
    
    def animate_step(i=0):
        if i < len(colors):
            button.config(bg=colors[i])
            win.after(50, lambda: animate_step(i+1))
    
    animate_step()
    win.after(200, lambda: button.config(bg=original_color))

def blueLED():
    global click_count
    update_click_counter()
    try:
        delay = float(LEDtime.get())
        brightness_percent = float(LEDbright.get())
        brightness = brightness_percent / 100.0
        
        # Визуальная обратная связь
        create_led_animation("blue", delay, brightness_percent)
        
        run_led(3, delay, brightness)
        
        # Анимация текста
        animate_text(blueBtn, "BLUE LED", "#3b82f6")
    except ValueError:
        messagebox.showerror("Ошибка", "Проверьте введённые данные!")

def redLED():
    global click_count
    update_click_counter()
    try:
        delay = float(LEDtime.get())
        brightness_percent = float(LEDbright.get())
        brightness = brightness_percent / 100.0
        
        # Визуальная обратная связь
        create_led_animation("red", delay, brightness_percent)
        
        run_led(5, delay, brightness)
        
        # Анимация текста
        animate_text(redBtn, "RED LED", "#ef4444")
    except ValueError:
        messagebox.showerror("Ошибка", "Проверьте введённые данные!")

def create_led_animation(color, delay, brightness):
    """Создает анимацию светодиода на экране"""
    canvas = win.winfo_children()[0]  # Получаем основной canvas
    
    if color == "blue":
        x, y, led_color = 400, 180, "#3b82f6"
    else:
        x, y, led_color = 400, 230, "#ef4444"
    
    # Создаем анимацию светодиода
    radius = brightness / 2  # Радиус зависит от яркости
    led_circle = canvas.create_oval(x-radius, y-radius, x+radius, y+radius, 
                                    fill=led_color, outline="white", width=2, tags="led")
    
    # Пульсация
    def pulse(i=0):
        if i < int(delay * 10):  # Количество пульсаций зависит от времени
            new_radius = radius * (1 + 0.2 * (i % 2))
            canvas.coords(led_circle, x-new_radius, y-new_radius, x+new_radius, y+new_radius)
            win.after(100, lambda: pulse(i+1))
        else:
            canvas.delete(led_circle)
    
    pulse()

def animate_text(widget, text, color):
    """Анимация текста на кнопке"""
    original_text = widget.cget("text")
    widget.config(text="▶ " + text)
    widget.config(fg="#ffffff")
    
    # Эффект пульсации
    def pulse(i=0):
        if i < 3:
            widget.config(fg="#ffff00" if i % 2 == 0 else "#ffffff")
            win.after(100, lambda: pulse(i+1))
        else:
            widget.config(text=original_text)
            widget.config(fg="white")
    
    pulse()

def on_title_click(event):
    """Обработка клика по заголовку"""
    global click_count
    update_click_counter()
    
    # Смена цвета заголовка
    colors = ["#ffffff", "#3b82f6", "#ef4444", "#22c55e", "#f59e0b", "#8b5cf6"]
    current_color = title_label.cget("fg")
    next_color = colors[(colors.index(current_color) + 1) % len(colors)] if current_color in colors else colors[0]
    title_label.config(fg=next_color)
    
    # Эффект тряски
    x, y = title_label.winfo_x(), title_label.winfo_y()
    for i in range(10):
        offset = random.randint(-3, 3)
        win.after(i * 20, lambda o=offset: title_label.place(x=x+o, y=y))

def on_slider_click(event):
    """Обработка клика по слайдеру"""
    global click_count
    update_click_counter()
    
    # Подсветка слайдера
    original_color = LEDbright.cget("troughcolor")
    LEDbright.config(troughcolor="#4a4a60")
    win.after(100, lambda: LEDbright.config(troughcolor=original_color))

def on_entry_click(event):
    """Обработка клика по полю ввода"""
    global click_count
    update_click_counter()
    
    # Подсветка поля
    LEDtime.config(bg="#3a3a50")
    win.after(100, lambda: LEDtime.config(bg="#2a2a40"))

def aboutMsg():
    global click_count
    update_click_counter()
    
    # Показываем статус Arduino
    status = "подключен" if arduino_connected else "эмуляция"
    
    messagebox.showinfo(
        "О программе",
        f"LED Контроллер v2.1\nInteractive Edition\n\n"
        f"Всего кликов: {click_count}\n"
        f"Режим: {status}\n"
        f"Активные LED: {len(active_leds)}\n\n"
        f"Кликайте всё!\n\n"
        f"January 2026\n"
    )
    
    # Анимация кнопки справки
    animate_button_click(aboutBtn)

def secret_effect():
    """Секретный эффект при 10 кликах"""
    global animation_active
    if animation_active:
        return
    
    animation_active = True
    original_bg = win.cget("bg")
    
    # Эффект мерцания
    colors = ["#ff0000", "#00ff00", "#0000ff", "#ffff00", "#ff00ff", "#00ffff"]
    for i in range(20):
        color = colors[i % len(colors)]
        win.after(i * 50, lambda c=color: win.config(bg=c))
    
    # Восстановление
    win.after(1000, lambda: win.config(bg=original_bg))
    win.after(1000, lambda: setattr(globals(), 'animation_active', False))

def rainbow_effect():
    """Радужный эффект при 25 кликах"""
    canvas = win.winfo_children()[0]
    
    # Создаем радужные круги
    for i in range(10):
        x = random.randint(50, 400)
        y = random.randint(50, 300)
        radius = random.randint(20, 50)
        color = random.choice(["#ff0000", "#ff8800", "#ffff00", "#00ff00", "#0088ff", "#8800ff"])
        
        circle = canvas.create_oval(x-radius, y-radius, x+radius, y+radius,
                                   fill=color, outline="white", width=1, tags="rainbow")
        win.after(i * 100, lambda c=circle: canvas.delete(c))

def celebration_effect():
    """Эффект праздника каждые 50 кликов"""
    for _ in range(20):
        x = random.randint(10, 440)
        y = random.randint(10, 340)
        create_particle(x, y)

def create_particle(x, y):
    """Создает частицу"""
    canvas = win.winfo_children()[0]
    size = random.randint(2, 8)
    color = random.choice(["#ff5555", "#55ff55", "#5555ff", "#ffff55", "#ff55ff", "#55ffff"])
    
    particle = canvas.create_oval(x, y, x+size, y+size, fill=color, outline="", tags="particle")
    
    # Анимация падения
    def fall(particle_id, speed=0):
        canvas.move(particle_id, 0, 5 + speed)
        if canvas.coords(particle_id)[1] < 350:
            win.after(50, lambda: fall(particle_id, speed + 0.5))
        else:
            canvas.delete(particle_id)
    
    fall(particle)

def create_ripple(canvas, x, y):
    """Создание круговой волны на холсте"""
    for i in range(1, 8):
        radius = i * 15
        color = random.choice(["#3b82f6", "#ef4444", "#22c55e"])
        ripple = canvas.create_oval(x-radius, y-radius, x+radius, y+radius, 
                                   outline=color, width=2, tags="ripple")
        win.after(i * 50, lambda r=ripple: canvas.delete(r))

def on_canvas_click(event):
    """Обработка клика по холсту"""
    global click_count
    update_click_counter()
    create_ripple(canvas, event.x, event.y)

# Создаем окно
win = tk.Tk()
win.title("LED Controller - Interactive Edition (без Arduino)")
win.geometry("500x400")
win.resizable(False, False)
win.configure(bg="#1e1e2f")

# Шрифты
font_title = ("Gabriola", 28, "bold")
font_text = ("Segoe Script", 12, "bold")
font_btn = ("Segoe Script", 11, "bold")

# Холст для фона
canvas = tk.Canvas(win, width=500, height=400, bg="#1e1e2f", highlightthickness=0)
canvas.pack()
canvas.bind("<Button-1>", on_canvas_click)

# Заголовок (кликабельный)
title_label = tk.Label(canvas, text="LED CONTROLLER", font=font_title, 
                       fg="white", bg="#1e1e2f", cursor="hand2")
title_label.place(relx=0.5, y=30, anchor="center")
title_label.bind("<Button-1>", on_title_click)

# Ввод времени
time_label = tk.Label(canvas, text="Время (сек)", font=font_text, 
                      fg="white", bg="#1e1e2f")
time_label.place(x=100, y=90, anchor="w")

LEDtime = tk.Entry(canvas, width=15, font=font_text, bg="#2a2a40", 
                   fg="white", insertbackground="white")
LEDtime.place(x=250, y=90, anchor="w")
LEDtime.insert(0, "1.0")  # Значение по умолчанию
LEDtime.bind("<Button-1>", on_entry_click)

# Яркость
bright_label = tk.Label(canvas, text="Яркость", font=font_text, 
                        fg="white", bg="#1e1e2f")
bright_label.place(x=100, y=140, anchor="w")

LEDbright = tk.Scale(canvas, from_=0, to=100, orient=tk.HORIZONTAL, 
                     length=150, bg="#1e1e2f", fg="white", 
                     troughcolor="#2a2a40", highlightthickness=0)
LEDbright.place(x=250, y=140, anchor="w")
LEDbright.set(75)  # Значение по умолчанию
LEDbright.bind("<Button-1>", on_slider_click)

# Кнопки с эффектами
blueBtn = tk.Button(canvas, text="BLUE LED", font=font_btn, bg="#3b82f6", 
                    fg="white", relief="flat", width=15, command=blueLED,
                    cursor="hand2")
blueBtn.place(x=100, y=200, anchor="w")

redBtn = tk.Button(canvas, text="RED LED", font=font_btn, bg="#ef4444", 
                   fg="white", relief="flat", width=15, command=redLED,
                   cursor="hand2")
redBtn.place(x=250, y=200, anchor="w")

aboutBtn = tk.Button(canvas, text="Справка", font=font_btn, bg="#22c55e", 
                     fg="white", relief="flat", width=15, command=aboutMsg,
                     cursor="hand2")
aboutBtn.place(x=100, y=250, anchor="w")

quitBtn = tk.Button(canvas, text="Закрыть", font=font_btn, bg="#6b7280", 
                    fg="white", relief="flat", width=15, command=win.quit,
                    cursor="hand2")
quitBtn.place(x=250, y=250, anchor="w")

# Счетчик кликов
counter_label = tk.Label(canvas, text="Кликов: 0", font=("Arial", 10), 
                         fg="#888888", bg="#1e1e2f")
counter_label.place(x=10, y=370)

# Индикаторы светодиодов
led_label = tk.Label(canvas, text="Индикация LED:", font=("Arial", 10), 
                     fg="#aaaaaa", bg="#1e1e2f")
led_label.place(x=350, y=150)

win.blue_indicator = tk.Label(canvas, text="Синий", font=("Arial", 9), 
                              fg="white", bg="#1e1e2f", width=8, relief="solid")
win.blue_indicator.place(x=360, y=180)

win.red_indicator = tk.Label(canvas, text="Красный", font=("Arial", 9), 
                             fg="white", bg="#1e1e2f", width=8, relief="solid")
win.red_indicator.place(x=360, y=210)

# Инструкция
instructions = tk.Label(canvas, text="💡 Кликайте всё! Каждый элемент реагирует.", 
                        font=("Arial", 9), fg="#aaaaaa", bg="#1e1e2f")
instructions.place(x=10, y=10)

# Статус Arduino
status_text = "Arduino: эмуляция" if not arduino_connected else "Arduino: подключен"
status_label = tk.Label(canvas, text=status_text, font=("Arial", 9), 
                        fg="#ff8800" if not arduino_connected else "#22c55e", 
                        bg="#1e1e2f")
status_label.place(x=350, y=10)

# Горячие клавиши
win.bind("<Escape>", lambda e: win.quit())
win.bind("<Control-q>", lambda e: win.quit())
win.bind("<space>", lambda e: blueLED())  # Пробел для синего LED
win.bind("<Control-r>", lambda e: redLED())  # Ctrl+R для красного LED
win.bind("<Control-a>", lambda e: aboutMsg())  # Ctrl+A для справки
win.bind("<Control-s>", lambda e: secret_effect())  # Ctrl+S для секретного эффекта

# Информация в консоли при запуске
print("=" * 50)
print("LED Controller - Interactive Edition")
print("Режим: Эмуляция (библиотека pyfirmata не установлена)")
print("Для реального управления Arduino установите:")
print("pip install pyfirmata")
print("И раскомментируйте код подключения в начале файла")
print("=" * 50)

win.mainloop()