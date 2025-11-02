import random
import csv
from datetime import datetime, timedelta
import os
from tkinter import *
from tkinter import messagebox
from tkinter.ttk import Combobox
from src_data.data import *


cache = {'routes': {}, 'passports': set(), 'cards': {}}


def get_route(from_city, to_city):
    """Получение маршрута"""
    key = (from_city, to_city)
    if key not in cache['routes']:
        for route in train_routes:
            if route[0] == from_city and route[1] == to_city:
                cache['routes'][key] = route
                break
        else:
            cache['routes'][key] = None
    return cache['routes'][key]


def generate_unique_value(existing_set, generator_func, max_attempts=1000):
    """Генерация уникального значения"""
    for _ in range(max_attempts):
        value = generator_func()
        if value not in existing_set:
            existing_set.add(value)
            return value
    return generator_func()


def generate_datetime(start_date="2025-01-01", end_date="2025-12-31"):
    """Генерация случайной даты и времени"""
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    
    random_date = start + timedelta(days=random.randint(0, (end - start).days))
    random_time = timedelta(hours=random.randint(0, 23), minutes=random.randint(0, 59))
    
    return (random_date + random_time).strftime("%Y-%m-%dT%H:%M")


def calculate_travel_time(distance, train_type):
    """Расчет времени в пути с учетом остановок"""
    speed = train_types[train_type]['speed']
    base_time = (distance / speed) * 60

    config = stop_configs.get(train_type, stop_configs['Пассажирский'])
    stops_time = (distance / config['interval']) * config['stop_time']
    additional_time = random.randint(*config['delay_range'])
    
    return int(base_time + stops_time + additional_time)


def generate_route():
    """Генерация уникального маршрута с использованием реальных номеров рейсов"""
    for _ in range(200):
        route = random.choice(train_routes)
        from_city, to_city, distance, available_numbers = route
        
        if from_city == to_city:
            continue
            
        train_type = random.choice(list(train_types.keys()))
        base_number_str = random.choice(available_numbers)
        base_number = int(''.join(filter(str.isdigit, base_number_str)))
        railway_code = railway_codes.get(from_city, ['А'])[0] if not isinstance(railway_codes.get(from_city), list) else random.choice(railway_codes[from_city])
        formatted_number = f"{base_number:03d}"
        train_number = f"{formatted_number}{railway_code}"
        departure_date = generate_datetime()

        date_key = departure_date.split('T')[0]
        route_key = (train_number, from_city, to_city, date_key)
        
        if route_key not in cache['routes']:
            cache['routes'][route_key] = True
            return from_city, to_city, train_type, train_number, departure_date

    from_city, to_city = random.sample([c for c in cities if c != from_city], 2)
    train_type = random.choice(list(train_types.keys()))

    number_range = train_types[train_type]['number_range']
    base_number = random.randint(number_range[0], number_range[1])
    formatted_number = f"{base_number:03d}"
    train_number = f"{formatted_number}{random.choice(['А', 'М', 'С'])}"
    
    return from_city, to_city, train_type, train_number, generate_datetime()


def generate_person():
    """Генерация данных пассажира"""
    gender = random.choice(['male', 'female'])
    
    if gender == 'male':
        first_name = random.choice(first_names_male)
        last_name = random.choice(last_names)
        middle_name = random.choice(middle_names_male)
    else:
        first_name = random.choice(first_names_female)
        last_name = random.choice(last_names) + 'а'
        middle_name = random.choice(middle_names_female)
    
    passport = generate_unique_value(cache['passports'], 
        lambda: f"{random.randint(1000, 9999)} {random.randint(100000, 999999)}")
    
    return f"{last_name} {first_name} {middle_name}", passport


def generate_seat(train_type):
    """Генерация класса и места с учетом весов"""
    available_classes = train_types[train_type]['classes']
    weights = [class_weights[train_type][cls] for cls in available_classes]
    
    train_class = random.choices(available_classes, weights=weights)[0]
    config = seat_configs.get(train_class, seat_configs['DEFAULT'])
    
    carriage = random.randint(config[0], config[1])
    seat = random.randint(config[2], config[3])
    
    return train_class, f"{carriage}-{seat} ({train_class})"


def generate_payment(prob_banks, prob_payment_sys):
    """Генерация данных оплаты"""
    bank = random.choices(bank_names, weights=prob_banks)[0]
    payment_system = random.choices(payment_system_names, weights=prob_payment_sys)[0]

    card_format = card_formats[payment_system].get(bank, card_formats[payment_system]['DEFAULT'])

    remaining_digits = ''.join([str(random.randint(0, 9)) for _ in range(12)])
    card_number = f"{card_format}{remaining_digits}"
    formatted_card = ' '.join([card_number[i:i+4] for i in range(0, 16, 4)])

    if cache['cards'].get(formatted_card, 0) >= 5:
        return generate_payment(prob_banks, prob_payment_sys)
    
    cache['cards'][formatted_card] = cache['cards'].get(formatted_card, 0) + 1
    return formatted_card


def calculate_price(distance, train_type, train_class):
    """Расчет стоимости билета на основе чистого тарифа"""
    base_price_per_km = train_types[train_type]['price_per_km']
    multiplier = class_multipliers.get(train_class, 1.0)

    base_cost = distance * base_price_per_km * multiplier

    variation = random.uniform(0.9, 1.1)
    final_price = base_cost * variation
    
    return int(final_price)


def generate_ticket(prob_banks, prob_payment_sys):
    """Генерация одного билета"""
    # Данные пассажира
    fio, passport = generate_person()
    
    # Маршрут
    from_city, to_city, train_type, train_number, departure_date = generate_route()
    
    # Информация о маршруте
    route = get_route(from_city, to_city)
    distance = route[2] if route else random.randint(300, 800)
    
    # Место
    train_class, seat_info = generate_seat(train_type)
    
    # Время прибытия и стоимость
    travel_time = calculate_travel_time(distance, train_type)
    arrival_date = (datetime.strptime(departure_date, "%Y-%m-%dT%H:%M") + 
                   timedelta(minutes=travel_time)).strftime("%Y-%m-%dT%H:%M")
    price = calculate_price(distance, train_type, train_class)
    
    # Оплата
    card_number = generate_payment(prob_banks, prob_payment_sys)
    
    return [fio, passport, from_city, to_city, departure_date, arrival_date, train_number, seat_info, price, card_number]


def write_to_csv(data, filename='output/train_tickets.csv'):
    """Сохранение данных в CSV"""
    headers = ['ФИО', 'Паспортные данные', 'Откуда', 'Куда', 'Дата отъезда', 'Дата приезда', 'Рейс', 'Вагон и место', 'Стоимость', 'Номер карты']
    
    os.makedirs('output', exist_ok=True)
    mode = 'w' if not os.path.exists(filename) else 'a'
    file_exists = os.path.isfile(filename) and mode == 'a'
    
    with open(filename, mode=mode, newline='', encoding='utf-8-sig') as file:
        writer = csv.writer(file, delimiter=';', quoting=csv.QUOTE_MINIMAL)
        if not file_exists:
            writer.writerow(headers)
        writer.writerow(data)


def generate_dataset(amount=50000, prob_banks=None, prob_payment_sys=None):
    """Генерация полного датасета"""
    if prob_banks is None:
        prob_banks = [0.2] * 5
    if prob_payment_sys is None:
        prob_payment_sys = [0.33, 0.33, 0.34]

    cache.update({'routes': {}, 'passports': set(), 'cards': {}})
    
    for i in range(amount):
        if i % (amount // 100) == 0 and amount >= 100:
            print(f'Генерация: {i/amount*100:.1f}%')
        
        ticket = generate_ticket(prob_banks, prob_payment_sys)
        write_to_csv(ticket)


def create_gui():
    """Создание графического интерфейса"""
    window = Tk()
    window.title("Генератор данных ЖД билетов")
    window.geometry('900x700')

    Label(window, text="Генератор синтетических данных ЖД билетов", 
          font='Arial 16 bold').place(relx=0.5, rely=0.05, anchor=CENTER)
    
    Label(window, text="Выберите необходимые параметры для генерации:", 
          font='Arial 12').place(relx=0.5, rely=0.1, anchor=CENTER)

    Label(window, text="Платежная система:", font='Arial 11').place(relx=0.5, rely=0.15, anchor=CENTER)
    
    payments = [('MIR', 0.245), ('VISA', 0.436), ('MASTERCARD', 0.627)]
    payment_combos = []
    
    for name, x_pos in payments:
        Label(window, text=f"{name}, %").place(relx=x_pos, rely=0.2)
        combo = Combobox(window, width=10, values=(10, 20, 30, 33, 40, 50, 60, 70, 80))
        combo.place(relx=x_pos, rely=0.25)
        payment_combos.append(combo)

    payment_combos[0].set('33')
    payment_combos[1].set('33')  
    payment_combos[2].set('34')

    Label(window, text="Банк:", font='Arial 11').place(relx=0.5, rely=0.35, anchor=CENTER)
    
    banks = [('GAZPROMBANK', 0.045), ('MTS BANK', 0.236), ('VTB', 0.427), ('SBERBANK', 0.618), ('TINKOFF', 0.809)]
    bank_combos = []
    
    for name, x_pos in banks:
        Label(window, text=f"{name}, %").place(relx=x_pos, rely=0.4)
        combo = Combobox(window, width=10, values=(10, 20, 30, 40, 50, 60, 70, 80, 90, 100))
        combo.current(1)
        combo.place(relx=x_pos, rely=0.45)
        bank_combos.append(combo)

    Label(window, text="Введите количество строк", font='Arial 12').place(relx=0.5, rely=0.6, anchor=CENTER)
    
    count_entry = Entry(window, width=20, font='Arial 12', justify='center')
    count_entry.place(relx=0.5, rely=0.65, anchor=CENTER)
    count_entry.insert(0, "50000")
    
    Label(window, text="Значение по умолчанию: 50000", font='Arial 8').place(relx=0.5, rely=0.7, anchor=CENTER)

    def start_generation():
        """Обработчик запуска генерации"""
        prob_payment = [float(c.get()) / 100 for c in payment_combos]
        prob_banks = [float(c.get()) / 100 for c in bank_combos]
        
        if sum(prob_banks) != 1.0 or sum(prob_payment) != 1.0:
            messagebox.showerror('Ошибка', 'Сумма процентов должна быть равна 100%')
        elif int(count_entry.get()) <= 0:
            messagebox.showerror('Ошибка', 'Некорректное количество строк')
        else:
            generate_dataset(
                amount=int(count_entry.get()),
                prob_banks=prob_banks,
                prob_payment_sys=prob_payment
            )
            messagebox.showinfo('Готово', 'Датасет успешно создан!')

    Button(window, text="Создать таблицу", command=start_generation,
           bg='lightblue', font='Arial 12').place(relx=0.5, rely=0.8, anchor=CENTER, width=200, height=40)
    
    window.mainloop()

if __name__ == '__main__':
    create_gui()