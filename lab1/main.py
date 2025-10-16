import random
import csv
from datetime import datetime, timedelta
import os
from tkinter import *
from tkinter import messagebox
from tkinter.ttk import Combobox
from src_data.data import cities, train_types, first_names_male, first_names_female, last_names, middle_names_male, middle_names_female, railway_codes


bank_names = ['GAZPROMBANK', 'MTS BANK', 'SBERBANK OF RUSSIA', 'TINKOFF BANK', 'VTB BANK']
payment_system_names = ['MIR', 'VISA', 'MASTERCARD']
train_routes = [] # Хранение данных о маршрутах


def read_train_routes(csv_filename):
    """Чтение данных о маршрутах поездов из CSV файла"""
    global train_routes
    try:
        with open(csv_filename, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            
            for line in lines[1:]:
                parts = line.strip().split(',')
                if len(parts) >= 4:
                    departure_city = parts[0]
                    arrival_city = parts[1]
                    distance = int(parts[2])
                    train_numbers = parts[3:]
                    
                    train_routes.append({
                        'departure': departure_city,
                        'arrival': arrival_city,
                        'distance': distance,
                        'train_numbers': train_numbers
                    })
                    
        print(f"Загружено {len(train_routes)} маршрутов из файла {csv_filename}")
        
    except FileNotFoundError:
        print(f"Ошибка: Файл '{csv_filename}' не найден.")
    except Exception as e:
        print(f"Ошибка при чтении файла: {e}")


def get_route_distance(from_city, to_city):
    """Получение расстояния между городами из данных CSV"""
    for route in train_routes:
        if route['departure'] == from_city and route['arrival'] == to_city:
            return route['distance']
    return None


def get_available_train_numbers(from_city, to_city):
    """Получение доступных номеров поездов для маршрута"""
    for route in train_routes:
        if route['departure'] == from_city and route['arrival'] == to_city:
            return route['train_numbers']
    return []


def is_valid_train_number(train_number, from_city, to_city, train_type):
    """Проверка, ходит ли поезд по данному направлению с учетом типа"""
    available_numbers = get_available_train_numbers(from_city, to_city)
    base_number = ''.join(filter(str.isdigit, train_number))
  
    number_range = train_types[train_type]['number_range']
    train_num = int(base_number)
    if not (number_range[0] <= train_num <= number_range[1]):
        return False
    
    return base_number in available_numbers


def generate_random_datetime(start_date="2024-01-01", end_date="2024-12-31", min_time="00:00", max_time="23:59"):
    """Генерация случайной даты и времени в указанном диапазоне"""
    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    
    time_between = end_dt - start_dt
    random_days = random.randint(0, time_between.days)
    random_date = start_dt + timedelta(days=random_days)
    
    min_time_obj = datetime.strptime(min_time, "%H:%M").time()
    max_time_obj = datetime.strptime(max_time, "%H:%M").time()
    
    min_seconds = min_time_obj.hour * 3600 + min_time_obj.minute * 60
    max_seconds = max_time_obj.hour * 3600 + max_time_obj.minute * 60
    random_seconds = random.randint(min_seconds, max_seconds)
    
    random_time = (datetime.min + timedelta(seconds=random_seconds)).time()
    random_datetime = datetime.combine(random_date, random_time)
    
    return random_datetime.strftime("%Y-%m-%dT%H:%M")


def generate_passport():
    """Генерация паспортных данных"""
    series = ''.join([str(random.randint(0, 9)) for _ in range(4)])
    number = ''.join([str(random.randint(0, 9)) for _ in range(6)])
    return f"{series} {number}"


def generate_fio():
    """Генерация ФИО"""
    gender = random.choice(['male', 'female'])
    
    if gender == 'male':
        first_name = random.choice(first_names_male)
        last_name = random.choice(last_names)
        middle_name = random.choice(middle_names_male)
    else:
        first_name = random.choice(first_names_female)
        last_name = random.choice(last_names) + 'а'
        middle_name = random.choice(middle_names_female)
    
    return f"{last_name} {first_name} {middle_name}"


def generate_train_number(train_type, from_city, to_city):
    """Генерация номера поезда с учетом маршрута и типа"""
    number_range = train_types[train_type]['number_range']
    railway_code = get_railway_code(from_city)
    
    available_numbers = get_available_train_numbers(from_city, to_city)
    if available_numbers:
        valid_numbers = [num for num in available_numbers if number_range[0] <= int(num) <= number_range[1]]
        if valid_numbers:
            base_number = random.choice(valid_numbers)
            return f"{base_number}{railway_code}"
    
    train_number = random.randint(number_range[0], number_range[1])
    return f"{train_number}{railway_code}"


def get_railway_code(city):
    """Определение кода железной дороги по городу отправления"""
    code = railway_codes.get(city, '')
    if not code:
        code = random.choice(list(set(railway_codes.values())))
    return code


def generate_train_class(train_type):
    """Генерация класса вагона согласно типу поезда с учетом особенностей"""
    available_classes = train_types[train_type]['classes']
    
    weights = []
    for cls in available_classes:
        if cls in ['1Р', '1Е', '1Б', '1А']:  # VIP классы
            weights.append(5)
        elif cls in ['1В', '1С', '1Л', '1И']:  # Бизнес классы
            weights.append(10)
        elif cls in ['2В', '2E', '2Э', '2Р']:  # Комфорт классы
            weights.append(20)
        else:  # Эконом классы
            weights.append(30)
    
    return random.choices(available_classes, weights=weights)[0]


def generate_seat(train_class):
    """Генерация места в вагоне с учетом класса"""
    if train_class in ['1Р', '1В', '1С', '2С', '2В', '2E', '1Е', '2Р', '2Е']:
        # Сидячие места (Сапсан, Стриж, Ласточка, сидячие вагоны)
        if train_class in ['1Р', '1В']:
            wagon = random.randint(1, 5)
            seat = random.randint(1, 24)
        else:
            wagon = random.randint(1, 15)
            seat = random.randint(1, 60)
    
    elif train_class in ['3Э']:
        # Плацкарт
        wagon = random.randint(1, 10)
        seat = random.randint(1, 54)
    
    elif train_class in ['2Э']:
        # Купе
        wagon = random.randint(1, 8)
        seat = random.randint(1, 36)
    
    elif train_class in ['1Б', '1Л']:
        # Люкс (СВ)
        wagon = random.randint(1, 6)
        seat = random.randint(1, 18)
    
    elif train_class in ['1А', '1И']:
        # Мягкий вагон
        wagon = random.randint(1, 4)
        seat = random.randint(1, 16)
    
    else:
        # Резервный вариант
        wagon = random.randint(1, 10)
        seat = random.randint(1, 36)
    
    return f"{wagon}-{seat}"


def calculate_price(from_city, to_city, train_type, train_class):
    """Расчет стоимости билета на основе расстояния, типа поезда и класса вагона"""
    distance = get_route_distance(from_city, to_city)
    if distance is None:
        distance = 500
    
    base_price_per_km = {
        'Сапсан': 8,
        'Ласточка': 5,
        'Стриж': 7,
        'скорый': 3,
        'пассажирский': 2
    }
    
    class_multipliers = {
        # Сапсан
        '1Р': 4.0,  # Купе-переговорная
        '1В': 3.0,  # 1 класс без переговорной
        '1С': 2.5,  # Бизнес-класс
        '2С': 1.0,  # Эконом-класс (база)
        '2В': 1.3,  # Экономический+
        '2E': 1.8,  # Вагон-бистро с питанием
        
        # Стриж
        '1Е': 4.5,  # СВ (VIP)
        '1Р': 3.2,  # 1 класс
        '2С': 1.2,  # 2 класс
        
        # Сидячие вагоны
        '1С': 1.5,  # Обычные сидячие
        '1В': 2.8,  # Индивидуальное размещение
        '2Р': 1.7,  # Повышенной комфортности
        '2Е': 1.1,  # Сидячий вагон
        
        # Плацкарт
        '3Э': 0.7,
        
        # Купе
        '2Э': 1.8,
        
        # Люкс (СВ)
        '1Б': 3.5,  # Бизнес-класс
        '1Л': 3.0,  # СВ
        
        # Мягкий вагон
        '1А': 4.0,  # С баром
        '1И': 3.8   # Без бара
    }
    
    base_price_per_km_value = base_price_per_km.get(train_type, 3)
    multiplier = class_multipliers.get(train_class, 1.0)
    variation = random.uniform(0.85, 1.15)
    price = int(distance * base_price_per_km_value * multiplier * variation)
    
    return price


def calculate_travel_time(from_city, to_city, train_type):
    """Расчет времени поездки на основе расстояния и скорости поезда"""
    distance = get_route_distance(from_city, to_city)
    if distance is None:
        return random.randint(240, 720)
    
    speed = train_types[train_type]['speed']
    base_minutes = int((distance / speed) * 60 * 1.3)
    stops_minutes = random.randint(30, 120)
    total_minutes = base_minutes + stops_minutes
    
    return total_minutes

def generate_card_number(bank, payment_system):
    """Генерация номера карты"""
    card_format = '{fig12} {fig3} {fig4}'
    
    if payment_system == 'MIR':
        if bank == 'SBERBANK OF RUSSIA':
            figures = '2202 20'
        elif bank == 'TINKOFF BANK':
            figures = '2200 70'
        elif bank == 'VTB BANK':
            figures = '2200 40' 
        else:
            figures = '2200 56'
    elif payment_system == 'MASTERCARD':
        if bank == 'SBERBANK OF RUSSIA':
            figures = '5228 60'
        elif bank == 'TINKOFF BANK':
            figures = '5389 94'
        elif bank == 'VTB BANK':
            figures = '5211 94'
        else:
            figures = '5112 23'
    else: # VISA
        if bank == 'SBERBANK OF RUSSIA':
            figures = '4039 33'
        elif bank == 'TINKOFF BANK':
            figures = '4377 73'
        elif bank == 'VTB BANK':
            figures = '4986 29'
        else:
            figures = '4306 43'
    
    argz = {'fig12': figures + str(random.randint(10, 99)), 
            'fig3': str(random.randint(1000, 9999)), 
            'fig4': str(random.randint(1000, 9999))}
    
    return card_format.format(**argz)


def possibility_generator(poss_vec, cat_vec):
    """Генерация случайного значения с учетом вероятностей"""
    return random.choices(cat_vec, weights=poss_vec)[0]


def generate_ticket_record(possibility_banks, possibility_payment_sys):
    """Генерация одной записи о покупке жд билета"""
    record = []
    
    # ФИО
    fio = generate_fio()
    record.append(fio)
    
    # Паспортные данные
    passport = generate_passport()
    record.append(passport)
    
    # Города
    valid_route = False
    attempts = 0
    while not valid_route and attempts < 100:
        route = random.choice(train_routes)
        from_city = route['departure']
        to_city = route['arrival']
        
        # Проверяем, что города разные
        if from_city != to_city:
            valid_route = True
        attempts += 1
    
    if not valid_route:
        from_city, to_city = random.sample(cities, 2)
    
    record.append(from_city)
    record.append(to_city)
    
    # Дата отъезда
    departure_date = generate_random_datetime()
    record.append(departure_date)
    
    # Находим валидную комбинацию типа поезда и номера
    valid_combination = False
    attempts = 0
    train_type = None
    train_number = None
    
    while not valid_combination and attempts < 50:
        train_type = random.choice(list(train_types.keys()))
        train_number = generate_train_number(train_type, from_city, to_city)
        if is_valid_train_number(train_number, from_city, to_city, train_type):
            valid_combination = True
        attempts += 1
    
    # Если не нашли подходящую комбинацию, используем любой доступный номер для маршрута
    if not valid_combination:
        available_numbers = get_available_train_numbers(from_city, to_city)
        if available_numbers:
            base_number = random.choice(available_numbers)
            railway_code = get_railway_code(from_city)
            train_number = f"{base_number}{railway_code}"
            for t_type, props in train_types.items():
                if props['number_range'][0] <= int(base_number) <= props['number_range'][1]:
                    train_type = t_type
                    break
            else:
                train_type = random.choice(list(train_types.keys()))
        else:
            train_number = generate_train_number(train_type, from_city, to_city)
    
    # Время прибытия
    departure_dt = datetime.strptime(departure_date, "%Y-%m-%dT%H:%M")
    travel_minutes = calculate_travel_time(from_city, to_city, train_type)
    arrival_dt = departure_dt + timedelta(minutes=travel_minutes)
    record.append(arrival_dt.strftime("%Y-%m-%dT%H:%M"))
    
    # Добавляем номер поезда в запись
    record.append(train_number)
    
    # Класс вагона и место
    train_class = generate_train_class(train_type)
    seat = generate_seat(train_class)
    record.append(f"{seat} ({train_class})")
    
    # Стоимость
    price = calculate_price(from_city, to_city, train_type, train_class)
    record.append(price)
    
    # Номер карты
    bank = possibility_generator(possibility_banks, bank_names)
    payment_system = possibility_generator(possibility_payment_sys, payment_system_names)
    card_number = generate_card_number(bank, payment_system)
    record.append(card_number)
    
    return record


def write_to_csv(data, filename='output/train_tickets.csv', overwrite=False):
    """Запись данных в CSV файл"""
    headers = ['ФИО', 'Паспортные данные', 'Откуда', 'Куда', 'Дата отъезда', 'Дата приезда', 'Рейс', 'Вагон и место', 'Стоимость', 'Номер карты']
    
    os.makedirs('output', exist_ok=True)

    mode = 'w' if overwrite or not os.path.exists(filename) else 'a'
    file_exists = os.path.isfile(filename) and mode == 'a'
    
    with open(filename, mode=mode, newline='', encoding='utf-8-sig') as file:
        writer = csv.writer(file, delimiter=';', quoting=csv.QUOTE_MINIMAL)
        
        if not file_exists:
            writer.writerow(headers)
        
        writer.writerow(data)


def generate_dataset(amount=50000, possibility_banks=None, possibility_payment_sys=None, overwrite=False):
    """Генерация полного датасета"""
    if possibility_banks is None:
        possibility_banks = [0.2, 0.2, 0.2, 0.2, 0.2]
    if possibility_payment_sys is None:
        possibility_payment_sys = [0.33, 0.33, 0.34]
    
    used_cards = {}
    
    for i in range(amount):
        if i % (amount // 100) == 0 and amount >= 100:
            progress = round((i / amount) * 100, 1)
            print(f'Генерация: {progress}%')
        
        record = generate_ticket_record(possibility_banks, possibility_payment_sys)

        card_number = record[-1]
        if card_number in used_cards:
            if used_cards[card_number] >= 5:
                bank = possibility_generator(possibility_banks, bank_names)
                payment_system = possibility_generator(possibility_payment_sys, payment_system_names)
                new_card = generate_card_number(bank, payment_system)
                record[-1] = new_card
                used_cards[new_card] = used_cards.get(new_card, 0) + 1
            else:
                used_cards[card_number] += 1
        else:
            used_cards[card_number] = 1

        write_to_csv(record, overwrite=(overwrite and i == 0))
    
    print("Генерация завершена!")


def create_gui():
    """Создание графического интерфейса"""
    window = Tk()
    window.title("Генератор данных ЖД билетов")
    window.geometry('900x700')

    lbl = Label(window, text="Генератор синтетических данных ЖД билетов", font='Arial 16 bold')  
    lbl.place(relx=0.5, rely=0.05, anchor=CENTER)
    
    lbl2 = Label(window, text="Выберите необходимые параметры для генерации:", font='Arial 12')  
    lbl2.place(relx=0.5, rely=0.1, anchor=CENTER)

    lbl3 = Label(window, text="Платежная система:", font='Arial 11')
    lbl3.place(relx=0.5, rely=0.15, anchor=CENTER)

    t1 = Label(window, text="MIR, %")
    t1.place(relx=0.245, rely=0.2)
    t2 = Label(window, text="VISA, %")
    t2.place(relx=0.436, rely=0.2)
    t3 = Label(window, text="MASTERCARD, %")
    t3.place(relx=0.627, rely=0.2)
    
    combo1 = Combobox(window, width=10)  
    combo1['values'] = (10, 20, 30, 33, 40, 50, 60, 70, 80)  
    combo1.current(3)
    combo1.place(relx=0.245, rely=0.25)

    combo2 = Combobox(window, width=10)  
    combo2['values'] = (10, 20, 30, 33, 40, 50, 60, 70, 80)  
    combo2.current(3)
    combo2.place(relx=0.436, rely=0.25)

    combo3 = Combobox(window, width=10)  
    combo3['values'] = (10, 20, 30, 33, 34, 40, 50, 60, 70, 80)  
    combo3.current(4)
    combo3.place(relx=0.627, rely=0.25)

    lbl4 = Label(window, text="Банк:", font='Arial 11')
    lbl4.place(relx=0.5, rely=0.35, anchor=CENTER)

    t6 = Label(window, text="GAZPROMBANK, %")
    t6.place(relx=0.045, rely=0.4)
    t7 = Label(window, text="MTS BANK, %")
    t7.place(relx=0.236, rely=0.4)
    t8 = Label(window, text="VTB, %")
    t8.place(relx=0.427, rely=0.4)
    t9 = Label(window, text="SBERBANK, %")
    t9.place(relx=0.618, rely=0.4)
    t10 = Label(window, text="TINKOFF, %")
    t10.place(relx=0.809, rely=0.4)
    
    combo6 = Combobox(window, width=10)  
    combo6['values'] = (10, 20, 30, 40, 50, 60, 70, 80, 90, 100)  
    combo6.current(1)
    combo6.place(relx=0.045, rely=0.45)

    combo7 = Combobox(window, width=10)  
    combo7['values'] = (10, 20, 30, 40, 50, 60, 70, 80, 90, 100)  
    combo7.current(1)
    combo7.place(relx=0.236, rely=0.45)

    combo8 = Combobox(window, width=10)  
    combo8['values'] = (10, 20, 30, 40, 50, 60, 70, 80, 90, 100)  
    combo8.current(1)
    combo8.place(relx=0.427, rely=0.45)

    combo9 = Combobox(window, width=10)  
    combo9['values'] = (10, 20, 30, 40, 50, 60, 70, 80, 90, 100)  
    combo9.current(1)
    combo9.place(relx=0.618, rely=0.45)
    
    combo10 = Combobox(window, width=10)  
    combo10['values'] = (10, 20, 30, 40, 50, 60, 70, 80, 90, 100)  
    combo10.current(1)
    combo10.place(relx=0.809, rely=0.45)

    lbl9 = Label(window, text="Введите количество строк", font='Arial 12')
    lbl9.place(relx=0.5, rely=0.6, anchor=CENTER)

    txt = Entry(window, width=20, font='Arial 12', justify='center')  
    txt.place(relx=0.5, rely=0.65, anchor=CENTER)
    txt.insert(0, "50000")

    lbl11 = Label(window, text="Значение по умолчанию: 50000", font='Arial 8')
    lbl11.place(relx=0.5, rely=0.7, anchor=CENTER)

    overwrite_var = BooleanVar()
    overwrite_check = Checkbutton(window, text="Перезаписать файл (если существует)", variable=overwrite_var, font='Arial 10')
    overwrite_check.place(relx=0.5, rely=0.75, anchor=CENTER)

    def on_button_click():
        possibility_payment_sys = [float(combo1.get())/100, float(combo2.get())/100, float(combo3.get())/100]
        possibility_banks = [float(combo6.get())/100, float(combo7.get())/100, float(combo8.get())/100, float(combo9.get())/100, float(combo10.get())/100]
        
        if sum(possibility_banks) != 1.0 or sum(possibility_payment_sys) != 1.0:
            messagebox.showinfo('Ошибка', 'Сумма вероятностей должна быть равна 100%')
        elif int(txt.get()) <= 0:
            messagebox.showinfo('Ошибка', 'Указано неправильное количество строк')
        else:
            amount = int(txt.get())
            generate_dataset(
                amount=amount, 
                possibility_banks=possibility_banks, 
                possibility_payment_sys=possibility_payment_sys,
                overwrite=overwrite_var.get()
            )
            messagebox.showinfo('Готово', 'Создание таблицы завершено!')

    btn = Button(window, text="Создать таблицу", command=on_button_click, bg='lightblue', font='Arial 12')
    btn.place(relx=0.5, rely=0.8, anchor=CENTER, width=200, height=40)
 
    info_label = Label(window, font='Arial 10', justify=LEFT)
    info_label.place(relx=0.5, rely=0.9, anchor=CENTER)

    window.mainloop()


if __name__ == '__main__':
    # Загружаем данные о маршрутах перед запуском
    read_train_routes("src_data/trains.csv")
    create_gui()