import tkinter as tk
from tkinter import PhotoImage
from tkinter import ttk
from tkinter import messagebox
import math
import json
import copy
import traceback



from tkinter import filedialog

from datetime import datetime

import os
import shutil
import subprocess
import tempfile
from pathlib import Path
LICENSE_MARK_FILE = os.path.join(os.getenv("APPDATA") or str(Path.home()), "ScalePro_license.ok")
LICENSE_TTL_SECONDS = 600  # 10 минут для теста
CRASH_LOG_FILE = os.path.join(os.getenv("TEMP") or str(Path.home()), "ScalePro_crash.log")




# =============================
# SIMPLE LICENSE
# =============================

# срок действия по ключам (в секундах)
KEY_TTLS = {
    "SCALEPRO101010": 600,        # 10 минут
    "SCALEPRO6060": 3600,       # 1 час
    "SCALEPRO1111": 86400,      # 1 день
    "SCALEPRO3333": 3 * 86400,  # 3 дня
    "SCALEPRO7777": 7 * 86400,  # 7 дней
}

def _license_save_mark(key: str):
    try:
        folder = os.path.dirname(LICENSE_MARK_FILE)
        if folder and not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)

        ts = datetime.now().timestamp()
        with open(LICENSE_MARK_FILE, "w", encoding="utf-8") as f:
            f.write(f"{key}|{ts}")
    except:
        pass



def _license_is_saved() -> bool:
    try:
        if not os.path.exists(LICENSE_MARK_FILE):
            return False

        with open(LICENSE_MARK_FILE, "r", encoding="utf-8") as f:
            txt = (f.read() or "").strip()

        if "|" not in txt:
            return False

        saved_key, saved_ts_txt = txt.split("|", 1)

        if saved_key not in KEY_TTLS:
            return False

        try:
            saved_ts = float(saved_ts_txt)
        except:
            return False

        ttl = int(KEY_TTLS.get(saved_key, 0))
        now_ts = datetime.now().timestamp()

        if (now_ts - saved_ts) <= ttl:
            return True

        try:
            os.remove(LICENSE_MARK_FILE)
        except:
            pass

        return False
    except:
        return False

    try:
        folder = os.path.dirname(LICENSE_MARK_FILE)
        if folder and not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)

        ts = datetime.now().timestamp()
        with open(LICENSE_MARK_FILE, "w", encoding="utf-8") as f:
            f.write(f"{key}|{ts}")
    except:
        pass




def simple_license_gate() -> bool:
    global LICENSE_OK
    if LICENSE_OK:
        return True

    if _license_is_saved():
        LICENSE_OK = True
        return True



    win = tk.Tk()
    win.title("Scale Pro — Лицензия")
    win.resizable(False, False)

    win.update_idletasks()
    w = 420
    h = 170
    x = (win.winfo_screenwidth() // 2) - (w // 2)
    y = (win.winfo_screenheight() // 2) - (h // 2)
    win.geometry(f"{w}x{h}+{x}+{y}")

    frm = ttk.Frame(win, padding=14)
    frm.pack(fill="both", expand=True)

    ttk.Label(frm, text="Введите лицензионный ключ:", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w")

    key_var = tk.StringVar()
    ent = ttk.Entry(frm, textvariable=key_var, width=44)
    ent.grid(row=1, column=0, sticky="we", pady=(6, 10))

    msg_var = tk.StringVar(value="")
    ttk.Label(frm, textvariable=msg_var, foreground="red").grid(row=2, column=0, sticky="w")

    result = {"ok": False}

    def _try_ok():
        global LICENSE_OK
        try:
            k = (key_var.get() or "").strip()
            if k not in KEY_TTLS:
                msg_var.set("Неверный ключ")
                return

            result["ok"] = True
            LICENSE_OK = True
            _license_save_mark(k)
            win.destroy()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при проверке ключа:\n{e}")






    ttk.Button(frm, text="ОК", command=_try_ok, width=12).grid(row=3, column=0, sticky="e", pady=(12, 0))

    ent.focus_set()
    ent.bind("<Return>", lambda e: _try_ok())
    ent.bind("<KP_Enter>", lambda e: _try_ok())

    win.mainloop()
    return bool(result["ok"])




# =============================
# GUI
# =============================


#import matplotlib.pyplot as plt
#from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

def resource_path(relative_path: str) -> str:
    import os
    import sys
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)


pareto_labels = []
pareto_values = []
budget_data = []
results_data = {
    "u_c": None,
    "k": 2.0,
    "U": None,
    "u_c_rel": None,
    "U_rel": None,
    "X": None,
    "fio": ""
}

K_TABLE_NORMAL = {

    "0.90": 1.645,
    "0.95": 1.960,
    "0.9545": 2.000,
    "0.99": 2.576,
    "0.9973": 3.000
}

# =============================
# ВШИТЫЕ ПРИМЕРЫ ПРОЕКТОВ
# (замени содержимое на свои 2 примера)
# =============================
EMBEDDED_EXAMPLES = {
    "Пример 1": {
        "k": 2.0,
        "tabs": [
            {
                "type": "A",
                "symbol": "N",
                "unit": "Ом",
                "desc": "Оценка стандартной неопределенности типа A\nвыполнена на основе серии повторных измерений\nсопротивления, полученных при калибровке\nэталонного омметра в стабильных лабораторных\nусловиях. Наблюдения проведены при неизменных\nнастройках прибора и постоянных внешних\nфакторах (температура, схема подключения,\nвремя стабилизации), что позволяет\nрассматривать полученную выборку как\nреализацию случайного процесса измерений.\nЗначение оценки принято равным среднему\nарифметическому результатов наблюдений, а\nстандартная неопределенность типа A\nопределена как стандартное отклонение\nсреднего, характеризующее случайную\nсоставляющую разброса показаний прибора.\nПредполагается нормальное распределение\nрезультатов измерений и отсутствие корреляции\nс другими источниками неопределенности.",
                "observations": [
                    "1000,12",
                    "999,98",
                    "1000,05",
                    "1000,20",
                    "1000,02",
                    "999,95",
                    "1000,08",
                    "1000,15",
                    "999,99",
                    "1000,11",
                    "1000,03",
                    "999,97",
                    "1000,06",
                    "1000,18",
                    "1000,01",
                    "1000,09",
                    "999,94",
                    "1000,13",
                    "1000,00",
                    "1000,07"
                ]
            },
            {
                "type": "B",
                "symbol": "Э",
                "unit": "Ом",
                "desc": "Оценка стандартной неопределенности типа B выполнена на основании данных\nсертификата калибровки применяемого эталонного омметра. Полуширина интервала\n±0,009 Ом принята по результатам калибровки и отражает неопределенность передачи\nразмера единицы сопротивления от эталона к измеряемому значению. Принято\nпрямоугольное распределение вероятности внутри заданного интервала. Данный\nисточник характеризует вклад неопределенности, обусловленный результатами\nкалибровки эталона, и учитывается в общем бюджете неопределенности совместно с\nдругими составляющими.",
                "distribution": "Нормальное",
                "interval_mode": "center",
                "center": "1000",
                "a": "0,009",
                "lower": "",
                "upper": "",
                "p": "0.9545"
            },
            {
                "type": "B",
                "symbol": "V",
                "unit": "Ом",
                "desc": "Оценка стандартной неопределенности типа B выполнена на основании анализа\nвозможного влияния контактных сопротивлений и нестабильности соединительных\nпроводников при измерении сопротивления. Центр интервала принят равным 0,011 Ом по\nрезультатам предварительных оценок и анализа условий измерений. Принято U-образное\nраспределение вероятности, отражающее повышенную вероятность появления крайних\nзначений внутри интервала по сравнению с центральной областью, что характерно для\nвлияния контактных эффектов и нестабильных переходных сопротивлений. Данный\nисточник учитывает дополнительную составляющую неопределенности, связанную с\nособенностями электрических соединений измерительной схемы, и включается в общий\nбюджет неопределенности совместно с другими источниками.",
                "distribution": "U-образное",
                "interval_mode": "center",
                "center": "1000",
                "a": "0,011",
                "lower": "",
                "upper": "",
                "p": "0.9545"
            },
            {
                "type": "B",
                "symbol": "G",
                "unit": "Ом",
                "desc": "Оценка стандартной неопределенности типа B выполнена на основании анализа возможного дрейфа показаний омметра и влияния условий окружающей среды в процессе\nизмерений. Интервал значений принят в пределах от 999,88 до 1000,09 Ом по\nрезультатам предыдущих наблюдений и анализа стабильности измерительной системы.\nПринято треугольное распределение вероятности, поскольку наиболее вероятные\nзначения сосредоточены вблизи центра интервала, а вероятность крайних значений\nуменьшается. Данный источник отражает дополнительную составляющую\nнеопределенности, связанную с изменчивостью показаний прибора во времени, и\nучитывается в общем бюджете неопределенности совместно с другими источниками.",
                "distribution": "Треугольное",
                "interval_mode": "bounds",
                "center": "",
                "a": "",
                "lower": "999,982",
                "upper": "1000,09",
                "p": "0.9545"
            },
            {
                "type": "B",
                "symbol": "J",
                "unit": "Ом",
                "desc": "Оценка стандартной неопределенности типа B выполнена на основании анализа влияния разрешающей способности измерительного прибора и округления результатов индикации. Полуширина интервала принята равной ±0,031 Ом, что соответствует возможному диапазону отклонения показаний, обусловленному дискретностью отсчета. Принято прямоугольное распределение вероятности, поскольку любое значение внутри заданного интервала считается равновероятным. Данный источник характеризует вклад неопределенности, связанный с ограниченной разрешающей способностью средства измерений, и учитывается в общем бюджете неопределенности совместно с другими составляющими.",
                "distribution": "Прямоугольное",
                "interval_mode": "center",
                "center": "1000",
                "a": "0,031",
                "lower": "",
                "upper": "",
                "p": "0.9545"
            }
        ]
    },

    "Пример 2": {
        "k": 2.0,
        "tabs": [
            {
                "type": "A",
                "symbol": "R",
                "unit": "В",
                "desc": "Разброс показаний вольтметра при 12 повторных считываниях одного и того же режима тока.",
                "observations": [
                    "10,02",
                    "10,05",
                    "9,98",
                    "9,97",
                    "10,04",
                    "10,03",
                    "10,01",
                    "10,00",
                    "9,99",
                    "9,97",
                    "10,02",
                    "9,98"
                ]
            },
            {
                "type": "B",
                "symbol": "K",
                "unit": "В",
                "desc": "Паспортная неопределенность воспроизведения напряжения постоянного тока эталоном.",
                "distribution": "Нормальное",
                "interval_mode": "center",
                "center": "10",
                "a": "0.045",
                "lower": "",
                "upper": "",
                "p": "0.9545"
            },
            {
                "type": "B",
                "symbol": "W",
                "unit": "В",
                "desc": "Доверительный интервал истинного значения напряжения постоянного тока по документам на эталон.",
                "distribution": "Нормальное",
                "interval_mode": "bounds",
                "center": "",
                "a": "",
                "lower": "9,97",
                "upper": "10,06",
                "p": "0.9545"
            },
            {
                "type": "B",
                "symbol": "Q",
                "unit": "В",
                "desc": "Неопределенность считывания из-за округления на индикаторе.",
                "distribution": "Прямоугольное",
                "interval_mode": "center",
                "center": "10",
                "a": "0.074",
                "lower": "",
                "upper": "",
                "p": "0.9545"
            },
            {
                "type": "B",
                "symbol": "H",
                "unit": "В",
                "desc": "Дискретность преобразования измерительного сигнала.",
                "distribution": "Прямоугольное",
                "interval_mode": "bounds",
                "center": "",
                "a": "",
                "lower": "9,95",
                "upper": "10,04",
                "p": "0.9545"
            },
            {
                "type": "B",
                "symbol": "D",
                "unit": "В",
                "desc": "Погрешность установки напряжение постоянного тока оператором.",
                "distribution": "Треугольное",
                "interval_mode": "center",
                "center": "10",
                "a": "0,009",
                "lower": "",
                "upper": "",
                "p": "0.9545"
            },
            {
                "type": "B",
                "symbol": "T",
                "unit": "В",
                "desc": "Нестабильность при точной подстройке на заданное значение.",
                "distribution": "Треугольное",
                "interval_mode": "bounds",
                "center": "",
                "a": "",
                "lower": "9.66",
                "upper": "10.22",
                "p": "0.9545"
            },
            {
                "type": "B",
                "symbol": "Y",
                "unit": "В",
                "desc": "Дрейф из-за прогрева элементов при работе.",
                "distribution": "Трапециевидное",
                "interval_mode": "center",
                "center": "10",
                "a": "0.112",
                "lower": "",
                "upper": "",
                "p": "0.9545"
            },
            {
                "type": "B",
                "symbol": "M",
                "unit": "В",
                "desc": "Медленное изменение показаний в течение серии.",
                "distribution": "Трапециевидное",
                "interval_mode": "bounds",
                "center": "4.999",
                "a": "5.000",
                "lower": "9.7",
                "upper": "10.3",
                "p": "0.9545"
            },
            {
                "type": "B",
                "symbol": "P",
                "unit": "В",
                "desc": "Редкие смещения к крайним значениям из-за внешних наводок.",
                "distribution": "U-образное",
                "interval_mode": "center",
                "center": "10",
                "a": "0.015",
                "lower": "",
                "upper": "",
                "p": "0.9545"
            },
            {
                "type": "B",
                "symbol": "Z",
                "unit": "В",
                "desc": "Кратковременные выбросы, тянущие показания к границам интервала.",
                "distribution": "U-образное",
                "interval_mode": "bounds",
                "center": "",
                "a": "",
                "lower": "9.9",
                "upper": "10.1",
                "p": "0.9545"
            }
        ]
    }
}





DEC_VALUE = 6
DEC_U = 6
DEC_U_REL = 4
DEC_W = 2
DEC_U_EXP = 4


def get_k_normal(p: str) -> float:
    if p not in K_TABLE_NORMAL:
        raise ValueError("Неизвестный уровень доверия")
    return K_TABLE_NORMAL[p]





# -----------------------------
# Тип B — стандартная неопределенность
# -----------------------------
def calc_u_B(distribution, a, p=None, beta=0.5):
    """
    distribution: строка (Нормальное, Равномерное, Треугольное, Трапециевидное)
    a: полуширина интервала
    p: уровень доверия (только для нормального)
    """

    if distribution in ("Равномерное", "Прямоугольное"):
        return a / math.sqrt(3)


    elif distribution == "Треугольное":
        return a / math.sqrt(6)

    elif distribution == "Трапециевидное":
        return a * math.sqrt((1 + (beta ** 2)) / 6)



    elif distribution in ("U-образное", "U-образный"):
        return a / math.sqrt(2)


    elif distribution == "Нормальное":
        k = get_k_normal(p)
        return a / k



    else:
        raise ValueError("Неизвестное распределение")

# =============================
# Расчет
# =============================
# =============================
# Расчет
# =============================
def calculate():
    if "notebook" not in globals():
        return

    global budget_data
    budget_data = []
    print("CALCULATE CALLED")
    
    report_data = {
        "results": {
            "u_c": results_data["u_c"],
            "k": results_data["k"],
            "U": results_data["U"]
        },
        "budget": budget_data
    }

    print("===== ОТЧеТ SCALE PRO =====")
    print("Результаты расчета:")
    print(f"u_c = {report_data['results']['u_c']}")
    print(f"k   = {report_data['results']['k']}")
    print(f"U   = {report_data['results']['U']}")
    print("\nБюджет неопределенности:")

    for item in report_data["budget"]:
        print(
            f"{item['symbol']} | "
            f"тип {item['type']} | "
            f"u = {item['u']}"
        )
    print("CALCULATE CALLED")
    #results_frame.pack(fill="x", padx=10, pady=10)  


    # ВАЖНО: здесь ВЕСЬ код calculate
    # (он у тебя уже есть, мы его не трогаем)

    u_values = []
    labels = []

    for tab_id in notebook.tabs():
        tab = notebook.nametowidget(tab_id)

        symbol = tab.symbol_entry.get()
        unit = tab.unit_entry.get()
        u_type = tab.type_var.get()

        # ---------- Тип A ----------
        if u_type == "A":
            values = []
            values_raw = []


            for e in tab.observation_entries:
                text = e.get().strip()
                values_raw.append(text)


                if text == "":
                    mark_error(e)
                    continue

                try:
                    value = float(text.replace(",", "."))
                    clear_error(e)
                    values.append(value)
                except ValueError:
                    mark_error(e)

            if len(values) < 2:
                continue

            n = len(values)
            mean = sum(values) / n
            s = math.sqrt(sum((x - mean) ** 2 for x in values) / (n - 1))
            u_A = s / math.sqrt(n)

            print(f"Источник: {symbol}")
            print(f"Тип: A")
            print(f"u_A = {u_A} {unit}")
            print("-" * 40)

            u_values.append(u_A)

            budget_data.append({
                "symbol": symbol,
                "unit": unit,
                "type": "A",
                "value": mean,
                "u": u_A,
                "dist": "Нормальное",
                "desc": tab.desc_text.get("1.0", "end").strip() if hasattr(tab, "desc_text") else "",
                "observations": values,
                "observations_raw": values_raw
            })




            labels.append(symbol)



        # ---------- Тип B ----------
        elif u_type == "B":
            try:
                distribution = tab.dist_var.get()
                p = tab.conf_var.get() if distribution == "Нормальное" else None

                if tab.interval_mode.get() == "center":
                    # x0 (центр) обязателен для "center"
                    center_text = tab.center_entry.get().strip()
                    if center_text == "":
                        mark_error(tab.center_entry)
                        continue
                    try:
                        center_val = float(center_text.replace(",", "."))
                        clear_error(tab.center_entry)
                    except ValueError:
                        mark_error(tab.center_entry)
                        continue

                    a_text = tab.a_entry.get().strip()

                    if a_text == "":
                        mark_error(tab.a_entry)
                        continue

                    try:
                        a = float(a_text.replace(",", "."))
                        clear_error(tab.a_entry)
                    except ValueError:
                        mark_error(tab.a_entry)
                        continue
                else:
                    lower_text = tab.lower_entry.get().strip()
                    upper_text = tab.upper_entry.get().strip()

                    if lower_text == "" or upper_text == "":
                        mark_error(tab.lower_entry)
                        mark_error(tab.upper_entry)
                        continue

                    try:
                        lower = float(lower_text.replace(",", "."))
                        upper = float(upper_text.replace(",", "."))
                        clear_error(tab.lower_entry)
                        clear_error(tab.upper_entry)
                        a = abs(upper - lower) / 2
                    except ValueError:
                        mark_error(tab.lower_entry)
                        mark_error(tab.upper_entry)
                        continue

                if distribution == "Трапециевидное":
                    beta_used = 0.5
                    u_B = calc_u_B(distribution, a, p, beta_used)
                else:
                    beta_used = None
                    u_B = calc_u_B(distribution, a, p)

                k_used = get_k_normal(p) if distribution == "Нормальное" else None


                u_values.append(u_B)
                labels.append(symbol)

                if tab.interval_mode.get() == "center":
                    value_num = center_val
                    value_txt = center_text
                else:
                    value_num = (lower + upper) / 2
                    value_txt = str(value_num)

                budget_data.append({
                    "symbol": symbol,
                    "unit": unit,
                    "type": "B",
                    "interval_mode": tab.interval_mode.get(),
                    "value": value_num,
                    "value_text": value_txt,
                    "a": a,
                    "lower": lower if tab.interval_mode.get() == "bounds" else None,
                    "upper": upper if tab.interval_mode.get() == "bounds" else None,

                    "u": u_B,
                    "dist": distribution,
                    "p": p,
                    "k_used": k_used,
                    "beta": beta_used,


                    "desc": tab.desc_text.get("1.0", "end").strip()
                })




            except Exception as e:
                print("Ошибка типа B:", e)



    if not u_values:
        print("Нет данных для расчета")
        return

    # --- суммарная стандартная неопределенность ---
    u_c = math.sqrt(sum(u ** 2 for u in u_values))

    results_data["u_c"] = u_c
    results_data["U"] = results_data["k"] * u_c

    # --- относительная расширенная неопределенность (ТОЛЬКО по кнопке/меню) ---
    if results_data.get("U_rel_enabled") is True:
        X_val = results_data.get("X")
        if X_val not in (None, 0):
            results_data["U_rel"] = abs(results_data["U"] / X_val) * 100
        else:
            results_data["U_rel"] = None
    else:
        results_data["U_rel"] = None









    print(f"Суммарная стандартная неопределенность u_c = {u_c}")
    print(f"Расширенная неопределенность U = {results_data['U']}")

    # --- данные для Парето ---
    total_u2 = sum((u ** 2) for u in u_values)

    global pareto_labels, pareto_values
    pareto_labels = labels
    pareto_values = [
        ((u ** 2) / total_u2 * 100) if total_u2 != 0 else 0
        for u in u_values
    ]

    print("\nВклады стандартных неопределенностей (по u^2):")
    for label, u in zip(labels, u_values):
        if total_u2 != 0:
            print(f"{label}: {(u ** 2) / total_u2 * 100:.2f} %")


def calculate_and_show_results():
    # сохраняем ФИО перед пересозданием вкладки результатов
    if hasattr(root, "fio_entry"):
        try:
            results_data["fio"] = root.fio_entry.get().strip()
        except:
            pass

    # --- удаляем старую вкладку "Результаты", если она есть ---
    for tab_id in notebook.tabs():
        tab = notebook.nametowidget(tab_id)
        if notebook.tab(tab_id, "text") == "Результаты":
            notebook.forget(tab)
            break

    try:
        if hasattr(root, "k_entry"):
            txt = root.k_entry.get().strip()
            if txt != "":
                results_data["k"] = float(txt.replace(",", "."))
    except ValueError:
        pass




    

    calculate()
    if results_data.get("U") is None:
        set_postcalc_buttons_visible(False)
        return
    set_postcalc_buttons_visible(True)

    
    # показываем кнопки справа только если есть результаты
    set_postcalc_buttons_visible(True)


    # 2. Создаем вкладку "Результаты"
    result_tab = ttk.Frame(notebook)
    notebook.add(result_tab, text="Результаты")

    # 3. Автоматически переключаемся на нее
    notebook.select(result_tab)


    # 4. Заголовок (пока только он)
    title = ttk.Label(
        result_tab,
        text="Результаты оценки неопределенности",
        font=("Arial", 16, "bold")
    )
    title.pack(pady=15)

    close_btn = ttk.Button(
        result_tab,
        text="✖ Закрыть вкладку",
        command=lambda: (set_postcalc_buttons_visible(False), notebook.forget(result_tab))
    )
    close_btn.pack(anchor="e", padx=20, pady=(0, 10))

    
    # ---------- Таблица бюджета неопределенности ----------
    table_frame = ttk.Frame(result_tab, borderwidth=1, relief="solid")
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    # --- настройки "без прокрутки" по умолчанию ---
    header_h = 80
    row_h = 28
    MAX_TABLE_HEIGHT = 420  # максимум высоты области строк (без шапки)

    # Шапка (отдельный Canvas — всегда закреплена)
    header_canvas = tk.Canvas(table_frame, bg="white", highlightthickness=0, height=header_h)
    header_canvas.pack(fill="x", side="top")

    # Контейнер для строк + скролл (скролл показываем только если не помещается)
    body_container = ttk.Frame(table_frame)
    body_container.pack(fill="both", expand=True)

    body_canvas = tk.Canvas(body_container, bg="white", highlightthickness=0)
    body_canvas.pack(side="left", fill="both", expand=True)

    v_scroll = ttk.Scrollbar(body_container, orient="vertical", command=body_canvas.yview)
    body_canvas.configure(yscrollcommand=v_scroll.set)

    def _compute_col_widths(canvas_width: int) -> list[int]:
        # 6 колонок: все адаптивные, но с минимальной шириной
        mins = [90, 120, 150, 160, 150, 160]   # min ширины колонок (можешь потом подправить)
        weights = [1, 1, 1, 1, 1, 1]           # все равны => сжимаются/растут одинаково

        if canvas_width < 50:
            return mins[:]  # защита

        total_min = sum(mins)

        # Если места меньше, чем сумма минимумов — пропорционально ужимаем ВСЕ
        if canvas_width <= total_min:
            scale = canvas_width / total_min
            widths = [max(40, int(m * scale)) for m in mins]
        else:
            # Если места больше — добавляем "лишнюю" ширину по весам
            extra = canvas_width - total_min
            wsum = sum(weights) if sum(weights) > 0 else 1
            widths = [m + int(extra * w / wsum) for m, w in zip(mins, weights)]

        # Добиваем округление, чтобы сумма была ровно canvas_width
        diff = canvas_width - sum(widths)
        widths[-1] += diff

        return widths


    def _draw_results_table(canvas_width: int):
        header_canvas.delete("all")
        body_canvas.delete("all")

        headers = [
            "Переменная",
            "Значение оценки",
            "Интервал",
            "Распределение вероятности",
            "Стандартная неопределенность",
            "Вклад в неопределенность"
        ]

        col_widths = _compute_col_widths(canvas_width)

        rows_count = len(budget_data) if budget_data else 0
        full_rows_h = row_h * rows_count

        # 1) Настраиваем высоту области строк и решаем, нужен ли скролл
        if full_rows_h <= MAX_TABLE_HEIGHT:
            # всё помещается — без прокрутки
            body_canvas.configure(height=max(1, full_rows_h))
            v_scroll.pack_forget()
        else:
            # не помещается — включаем прокрутку
            body_canvas.configure(height=MAX_TABLE_HEIGHT)
            v_scroll.pack(side="right", fill="y")

        # 2) Рисуем шапку (в header_canvas)
        x = 0
        for text, width in zip(headers, col_widths):
            header_canvas.create_rectangle(x, 0, x + width, header_h, outline="black", width=1)
            header_canvas.create_text(
                x + width / 2,
                header_h / 2,
                text=text,
                width=width - 10,
                font=("Times New Roman", 11, "bold"),
                justify="center",
                anchor="center"
            )
            x += width
        header_canvas.configure(scrollregion=(0, 0, sum(col_widths), header_h))

        # 3) Если данных нет — только шапка
        if not budget_data:
            body_canvas.configure(scrollregion=(0, 0, sum(col_widths), 1))
            return

        # 4) Рисуем строки (в body_canvas)
        total_u2 = sum((item.get("u", 0) ** 2) for item in budget_data)

        y = 0
        for item in budget_data:
            u_val = item.get("u", 0)
            w = ((u_val ** 2) / total_u2 * 100) if total_u2 != 0 else 0
            unit = item.get("unit", "")

            sym = item.get("symbol", "")

            value_str = ""
            if isinstance(item.get("value"), (int, float)):
                value_str = f"{item['value']:.3f}"
                if unit:
                    value_str += f" {unit}"

            interval_str = ""
            if item.get("type") == "B":
                if item.get("lower") is not None and item.get("upper") is not None:
                    interval_str = f"{item.get('lower')} … {item.get('upper')}"
                elif item.get("a") is not None:
                    interval_str = f"a = {item.get('a')}"

            dist_txt = item.get("dist", "")
            if dist_txt == "Равномерное":
                dist_txt = "Прямоугольное"

            u_str = ("{:.%df}" % DEC_U).format(u_val)
            if unit:
                u_str += f" {unit}"

            w_str = ("{:.%df}%%" % DEC_W).format(w)

            row_values = [sym, value_str, interval_str, dist_txt, u_str, w_str]

            x = 0
            for cell_text, width in zip(row_values, col_widths):
                body_canvas.create_rectangle(x, y, x + width, y + row_h, outline="black", width=1)
                body_canvas.create_text(
                    x + width / 2,
                    y + row_h / 2,
                    text=cell_text,
                    width=width - 10,
                    font=("Times New Roman", 12),
                    justify="center",
                    anchor="center"
                )
                x += width

            y += row_h

        body_canvas.configure(scrollregion=(0, 0, sum(col_widths), y))

    def _on_table_resize(event):
        if event.width < 50:
            return
        _draw_results_table(event.width)

    # Перерисовка при изменении ширины (body_canvas растягивается вместе с окном)
    body_canvas.bind("<Configure>", _on_table_resize)

    # Первая отрисовка
    body_canvas.update_idletasks()
    _draw_results_table(body_canvas.winfo_width())



    

    results_frame = ttk.Frame(result_tab)
    results_frame.pack(anchor="nw", padx=20, pady=(10, 10))

    
    
    # ---------- Заполнение таблицы бюджета неопределенности ----------
    if not budget_data:
        pass



    results_frame = ttk.Frame(result_tab)
    results_frame.pack(anchor="nw", padx=20, pady=(10, 10))

 
    LABEL_FONT = ("Times New Roman", 10)
    VALUE_FONT = ("Times New Roman", 10, "bold")
    RESULT_ENTRY_W = 18

    
    # ----- строка: суммарная неопределенность -----
    ttk.Label(
        results_frame,
        text="Суммарная стандартная неопределенность u_s",
        font=("Times New Roman", 12)
    ).grid(row=0, column=0, sticky="w", padx=5, pady=4)

    u_c_entry = ttk.Entry(
        results_frame,
        width=RESULT_ENTRY_W,
        justify="center",
        font=VALUE_FONT,
        foreground="red"
    )

    u_c_entry.grid(row=0, column=1, sticky="w", padx=10, pady=4)
    u_c_entry.insert(0, f"{results_data['u_c']:.{DEC_U}f}")

    # ----- относительная расширенная неопределенность -----
    if results_data.get("U_rel") is not None:
        ttk.Label(
            results_frame,
            text="Относительная расширенная неопределенность, %",
            font=("Times New Roman", 12)
        ).grid(row=5, column=0, sticky="w", padx=5, pady=4)

        ttk.Label(
            results_frame,
            text=f"{results_data['U_rel']:.{DEC_U_REL}f} %",
            font=("Times New Roman", 11, "bold"),
            foreground="blue",
            width=16,
            anchor="center"
        ).grid(row=5, column=1, sticky="w", padx=10, pady=4)




    # ----- строка: коэффициент охвата k -----
    ttk.Label(
        results_frame,
        text="Коэффициент охвата k",
        font=("Times New Roman", 12)
    ).grid(row=1, column=0, sticky="w", padx=5, pady=4)

    # ВАЖНО: StringVar должен жить ДОЛГО (иначе поле может "пустеть")
    root.k_var = tk.StringVar(value=f"{results_data['k']:.2f}")

    k_entry = ttk.Entry(
        results_frame,
        width=RESULT_ENTRY_W,
        justify="center",
        font=VALUE_FONT,
        foreground="red",
        textvariable=root.k_var
    )
    k_entry.grid(row=1, column=1, sticky="w", padx=10, pady=4)

    root.k_entry = k_entry


   

    # ----- строка: расширенная неопределенность -----
    ttk.Label(
        results_frame,
        text="Расширенная неопределенность U",
        font=("Times New Roman", 12)
    ).grid(row=2, column=0, sticky="w", padx=5, pady=4)

    U_entry = ttk.Entry(
        results_frame,
        width=RESULT_ENTRY_W,
        justify="center",
        font=VALUE_FONT,
        foreground="red"
    )

    U_entry.grid(row=2, column=1, sticky="w", padx=10, pady=4)
    U_entry.insert(0, f"{results_data['U']:.{DEC_U_EXP}f}")
  

    # ----- строка: ФИО -----
    ttk.Label(
        results_frame,
        text="ФИО (расчет выполнил)",
        font=("Times New Roman", 12)
    ).grid(row=7, column=0, sticky="w", padx=5, pady=4)

    fio_entry = ttk.Entry(
        results_frame,
        width=RESULT_ENTRY_W,
        justify="center",
        font=VALUE_FONT
    )


    fio_entry.grid(row=7, column=1, sticky="w", padx=10, pady=4)
    fio_entry.insert(0, results_data.get("fio", ""))

    root.fio_entry = fio_entry




   


    
def build_report_data():



    if hasattr(root, "fio_entry"):
        results_data["fio"] = root.fio_entry.get().strip()

    return {
        "title": "Отчет об оценке неопределенности измерений",
        "number": "SP-001",
        "date": datetime.now().strftime("%d.%m.%Y"),
        "fio": results_data.get("fio", ""),

        "results": {
            "u_c": results_data["u_c"],
            "U": results_data["U"],
            "k": results_data["k"],
            "U_rel": results_data.get("U_rel")
        },

        "sources": budget_data,
        "pareto": {
            "labels": pareto_labels,
            "values": pareto_values
        }
    }

def open_u_rel_dialog():
    # нельзя считать, если еще не считали U
    if results_data.get("U") in (None, 0):
        messagebox.showerror("Ошибка", "Сначала нажми Рассчитать (F5), чтобы получить U.")
        return

    win = tk.Toplevel(root)
    win.title("Расчет относительной расширенной неопределенности")
    win.resizable(False, False)
    win.grab_set()

    ttk.Label(
        win,
        text="Введи измеренное значение X (вручную):",
        font=("Times New Roman", 11)
    ).grid(row=0, column=0, padx=12, pady=(12, 6), sticky="w")

    x_entry = ttk.Entry(
        win,
        width=18,
        justify="center",
        font=("Times New Roman", 11, "bold")
    )
    x_entry.grid(row=1, column=0, padx=12, pady=(0, 10), sticky="w")

    if results_data.get("X") not in (None, 0):
        x_entry.insert(0, str(results_data["X"]).replace(".", ","))

    def do_calc():
        txt = x_entry.get().strip()
        if txt == "":
            messagebox.showerror("Ошибка", "X не введен.")
            return
        try:
            X_val = float(txt.replace(",", "."))
        except ValueError:
            messagebox.showerror("Ошибка", "X введен неверно.")
            return

        if X_val == 0:
            messagebox.showerror("Ошибка", "X не может быть 0.")
            return

        results_data["X"] = X_val
        results_data["U_rel_enabled"] = True
        results_data["U_rel"] = abs(results_data["U"] / X_val) * 100

        # сохраняем ФИО перед пересозданием вкладки результатов
        if hasattr(root, "fio_entry"):
            try:
                results_data["fio"] = root.fio_entry.get().strip()
            except:
                pass

        win.destroy()
        calculate_and_show_results()



    ttk.Button(
        win,
        text="Рассчитать",
        command=do_calc
    ).grid(row=2, column=0, padx=12, pady=(0, 12), sticky="w")

    x_entry.focus_set()
    x_entry.bind("<Return>", lambda e: do_calc())
    x_entry.bind("<KP_Enter>", lambda e: do_calc())


    x_entry.bind("<Return>", lambda e: do_calc())
    x_entry.bind("<KP_Enter>", lambda e: do_calc())




def on_f5(event=None):
    calculate_and_show_results()

def build_report():
    open_report_pdf()

def save_report_html():
    report = build_report_data()

    file_path = filedialog.asksaveasfilename(
        defaultextension=".html",
        filetypes=[("HTML файл", "*.html")]
    )

    if not file_path:
        return

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(build_html_report_v2(report))

    messagebox.showinfo("Готово", "HTML-отчет успешно сохранен")
def find_chromium_browser():
    # 1) пробуем через PATH
    candidates = [
        shutil.which("msedge"),
        shutil.which("msedge.exe"),
        shutil.which("chrome"),
        shutil.which("chrome.exe")
    ]
    for c in candidates:
        if c:
            return c

    # 2) типовые пути Windows
    possible_paths = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
    ]
    for p in possible_paths:
        if os.path.exists(p):
            return p

    return None

def find_foxit_reader():
    candidates = [
        shutil.which("FoxitReader.exe"),
        shutil.which("FoxitReader"),
    ]
    for c in candidates:
        if c:
            return c

    possible_paths = [
        r"C:\Program Files\Foxit Software\Foxit PDF Reader\FoxitPDFReader.exe",
        r"C:\Program Files (x86)\Foxit Software\Foxit PDF Reader\FoxitPDFReader.exe",
        r"C:\Program Files\Foxit Software\Foxit Reader\FoxitReader.exe",
        r"C:\Program Files (x86)\Foxit Software\Foxit Reader\FoxitReader.exe",
    ]
    for p in possible_paths:
        if os.path.exists(p):
            return p

    return None


def open_pdf_with_viewer(pdf_path):
    foxit = find_foxit_reader()
    try:
        if foxit:
            subprocess.Popen([foxit, pdf_path])
        else:
            os.startfile(pdf_path)
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось открыть PDF.\n{e}")


def open_report_pdf():
    report = build_report_data()

    browser = find_chromium_browser()
    if not browser:
        messagebox.showerror(
            "Ошибка",
            "Не найден Google Chrome или Microsoft Edge.\n"
            "Установи один из них и попробуй снова."
        )
        return

    html_text = build_html_report_v2(report)

    tmp_html = tempfile.NamedTemporaryFile(delete=False, suffix=".html", mode="w", encoding="utf-8")
    tmp_html.write(html_text)
    tmp_html.close()

    tmp_pdf = tempfile.NamedTemporaryFile(
    delete=False,
    prefix="ScalePro_Report_",
    suffix=".pdf"
    )

    tmp_pdf.close()

    html_uri = Path(tmp_html.name).as_uri()

    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--virtual-time-budget=12000",
        "--no-pdf-header-footer",
        "--pdf-no-header-footer",
        "--print-to-pdf-no-header",
        "--print-to-pdf=" + str(Path(tmp_pdf.name)),
        html_uri
    ]

    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось сформировать PDF.\n{e}")
        try:
            os.unlink(tmp_html.name)
        except:
            pass
        try:
            os.unlink(tmp_pdf.name)
        except:
            pass
        return

    try:
        os.unlink(tmp_html.name)
    except:
        pass

    open_pdf_with_viewer(tmp_pdf.name)



def save_report_pdf():
    print("SAVE_REPORT_PDF CALLED")
    report = build_report_data()

    pdf_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF файл", "*.pdf")]
    )
    if not pdf_path:
        return

    browser = find_chromium_browser()
    if not browser:
        messagebox.showerror(
            "Ошибка",
            "Не найден Google Chrome или Microsoft Edge.\n"
            "Установи один из них и попробуй снова."
        )
        return

    # 1) временный HTML (внутри программы, пользователю не показываем)
    html_text = build_html_report_v2(report)

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".html", mode="w", encoding="utf-8")
    tmp.write(html_text)
    tmp.close()

    html_uri = Path(tmp.name).as_uri()

    # 2) печать в PDF через движок браузера (как Ctrl+P -> Save as PDF)
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--virtual-time-budget=12000",
        "--no-pdf-header-footer",
        "--pdf-no-header-footer",
        "--print-to-pdf-no-header",
        "--print-to-pdf=" + str(Path(pdf_path)),
        html_uri
    ]

    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось сформировать PDF.\n{e}")
        try:
            os.unlink(tmp.name)
        except:
            pass
        return

    # удаляем временный html
    try:
        os.unlink(tmp.name)
    except:
        pass

    messagebox.showinfo("Готово", "PDF-отчет успешно сохранен")


def build_html_report_v2(report):
    from datetime import date
    today = date.today().strftime("%d.%m.%Y")

    html = r"""
<html>
<head>
<html>
<head>
<meta charset="utf-8">
<title>Scale Pro — Отчет об оценке неопределенности измерений</title>


<style>

@media print {

  @page {
    size: A4 portrait;
    margin: 15mm;

    @bottom-right {
      content: counter(page) " стр из " counter(pages);
      font-family: "Times New Roman";
      font-size: 10pt;
    }
  }

  @page pareto {
    size: A4 landscape;
    margin: 12mm;

    @bottom-right {
      content: counter(page) " стр из " counter(pages);
      font-family: "Times New Roman";
      font-size: 10pt;
    }
  }

  @page budget {
    size: A4 landscape;
    margin: 8mm;

    @bottom-right {
      content: counter(page) " стр из " counter(pages);
      font-family: "Times New Roman";
      font-size: 10pt;
    }
  }

  .pareto-page { page: pareto; }
  .budget-page { page: budget; }
}



body { font-family:"Times New Roman"; padding:0px; font-size:10pt; }
p { margin-top:0; margin-bottom:0; text-indent:1.25cm; }
.page.fullwidth { padding-left:0; padding-right:0; }
h2 { margin-top:28px; font-size:14pt; font-weight:bold; font-style:normal; }
h1 { font-size:16pt; font-weight:bold; }
.page { page-break-after: always; break-after: page; page-break-inside:auto; }
.budget-table {
  border-collapse: collapse;
  width: 100%;
  table-layout: fixed;
}

.budget-table th, .budget-table td {
  border: 1px solid black;
  text-align: center;
  vertical-align: middle;
  padding: 6px;
  font-family: "Times New Roman";
  font-size: 10pt;
}

.budget-table th.vertical {
  height: 140px;
  padding: 0;
  position: relative;
}

.budget-table th.vertical > div {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%) rotate(-90deg);
  transform-origin: center;
  white-space: nowrap;
  font-family: "Times New Roman";
  font-size: 10pt;
  font-weight: bold;
}





</style>

<script>
window.MathJax = { tex: { inlineMath: [['$', '$']] } };
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>
</head>
<body>
"""

    symbols = [src.get("symbol","") for src in report["sources"] if src.get("symbol","")]

    if symbols:
        model_formula = " + ".join([f"{s}^2" for s in symbols])
    else:
        model_formula = ""


    
    html += """
<div class="page" style="margin-top:0px;">

  <!-- Заголовок по центру, остальной текст НЕ по центру -->
  <div style="text-align:center;">
    <h1 style="font-size:15pt; margin:0; padding:0;">
      Отчет об оценке неопределенности измерений №____
    </h1>
  </div>

  <!-- Карточка 1 -->
  <div style="border:1px solid #cfcfcf; border-radius:12px; overflow:hidden; margin-top:10px;">
    <div style="background:#f2f2f2; padding:10px 16px; font-weight:bold; font-size:13pt; text-align:left;">
      Описание оценки и метода оценки неопределенности
    </div>

    <div style="padding:10px 16px; text-align:justify; font-size:14pt; line-height:1.15; font-style:italic;">
      <p style="margin:0; text-indent:1.25cm;">
        Оценка неопределенности результата измерения выполнена в соответствии с международным руководством
        JCGM 100:2008 «Evaluation of measurement data — Guide to the expression of uncertainty in measurement (GUM)».
      </p>

      <p style="margin:6px 0 0 0; text-indent:1.25cm;">
        При выполнении оценки также применены положения РИ 03-07.13 СМ
        «Выражение и оценивание неопределенности результатов измерения», а также требования
        СТ РК 2.184-2010 «Оценка неопределенности при калибровке и поверке средств измерений».
      </p>

      <p style="margin:6px 0 0 0; text-indent:1.25cm;">
        Оценка неопределенности выполнена путем идентификации источников неопределенности,
        количественной оценки стандартных неопределенностей методами типа A и типа B.
      </p>
    </div>
  </div>

  <!-- Карточка 2 -->
  <div style="border:1px solid #cfcfcf; border-radius:12px; overflow:hidden; margin-top:10px;">
    <div style="background:#f2f2f2; padding:10px 16px; font-weight:bold; font-size:13pt; text-align:left;">
      Описание математической модели измерения
    </div>

    <div style="padding:10px 16px; text-align:justify; font-size:14pt; line-height:1.15; font-style:italic;">
      <p style="margin:0; text-indent:1.25cm;">
        Суммарная стандартная неопределенность результата измерения определяется путем объединения стандартных неопределенностей входных величин методом корневой суммы квадратов при условии отсутствия корреляции между входными величинами и принятии коэффициентов чувствительности равными единице.
      </p>
    </div>
  </div>

  <!-- Карточка 3 -->
  <div style="border:1px solid #cfcfcf; border-radius:12px; overflow:hidden; margin-top:10px;">

    <!-- ВАЖНО: не используем h2 (у него margin-top:28px в CSS) -->
    <div style="background:#f2f2f2; padding:10px 16px; font-weight:bold; font-size:13pt; text-align:left;">
      Математическая модель измерения
    </div>

    <div style="padding:10px 16px; text-align:justify; font-size:14pt; line-height:1.15; font-style:italic;">

      <p style="margin:0; text-indent:0; text-align:center;">
        $$ u_c = \\sqrt{\\sum_{i=1}^{n} u_i^2} $$
      </p>

      <p style="margin:6px 0 0 0; text-indent:0;">где:</p>

      <p style="margin:0; text-indent:0;">
        u<sub>c</sub> — суммарная стандартная неопределённость результата измерения
      </p>

      <p style="margin:0; text-indent:0;">
        u<sub>i</sub> — стандартная неопределённость i-го источника неопределённости
      </p>

      <p style="margin:0; text-indent:0;">
        n — количество источников неопределённости
      </p>

      <p style="margin:8px 0 0 0; text-indent:0;">
        В соответствии с принятыми условными обозначениями:
      </p>
"""

    if model_formula:
        html += f'''
      <p style="margin:6px 0 0 0; text-indent:0; text-align:center; font-size:12pt; font-style:italic;">
        $$ u_c = \\sqrt{{{model_formula}}} $$
      </p>
'''

    html += """
    </div>
  </div>

</div>
"""




    for src in report["sources"]:
        if str(src.get("type", "")).strip().upper() in ("A", "А"):

            html += '<div class="page">'

            symbol = src.get("symbol", "")
            unit = src.get("unit", "")
            desc = src.get("desc", "")
            value_num = src.get("value", 0)
            u_num = src.get("u", 0)

            # 1) собираем строки таблицы наблюдений заранее (чтобы не рвать HTML на куски)
            rows = []

            obs_list = src.get("observations_raw") or src.get("observations", [])

            for i, val in enumerate(obs_list, start=1):
                rows.append(
                    f"<tr>"
                    f"<td align='center'>{i}</td>"
                    f"<td align='center'>{val}</td>"
                    f"</tr>"
                )
            rows_html = "\n".join(rows)

            # 2) одна цельная страница Type A
            html += f"""
<div style="font-size:14pt; font-weight:bold; margin-bottom:14px;">
Источник стандартной неопределенности (тип A)
</div>

<div style="border:1px solid #cfcfcf; border-radius:12px; overflow:hidden; font-size:12pt;">
  <div style="background:#f2f2f2; padding:14px 18px; font-weight:bold;">
    Параметры источника
  </div>

  <div style="padding:18px; display:flex; gap:20px; align-items:flex-start;">


    <div style="width:60%;">

      <div style="display:grid; grid-template-columns: 220px 1fr; row-gap:10px; column-gap:10px;">
        <div><b>Переменная:</b></div><div><i>{symbol}</i></div>
        <div><b>Тип:</b></div><div><i>A</i></div>
        <div><b>Распределение:</b></div><div><i>Нормальное</i></div>
        <div><b>Значение оценки:</b></div><div><i>{value_num:.3f} {unit}</i></div>
        <div><b>Стандартная неопределенность:</b></div><div><i>{u_num:.3f} {unit}</i></div>
      </div>

      <div style="height:18px;"></div>

<div style="border:1px solid #cfcfcf; border-radius:12px; overflow:hidden; font-size:12pt;">
  <div style="background:#f2f2f2; padding:14px 18px; font-weight:bold;">
    Формула расчета
  </div>

  <div style="padding:18px; text-align:center;">
    $$
    u_A = \\sqrt{{\\frac{{1}}{{n\\,(n-1)}}\\sum_{{i=1}}^{{n}}(x_i-\\bar{{x}})^2}}
    $$
  </div>
</div>
      <div style="margin-top:16px;">
      <b>Описание источника</b><br>
      <i style="display:block; text-align:justify;">{desc}</i>
      </div>




      </div>
     


    <div style="width:1px; background:#d6d6d6;"></div>

    <div style="width:40%;">
      <div style="text-align:center; font-weight:bold; margin-bottom:10px;">
        Результаты наблюдений
      </div>

      <table border="1" width="100%" cellpadding="8" cellspacing="0" style="border-collapse:collapse; font-size:10pt;">
        <tr>
          <th style="width:70px;">№</th>
          <th>Значение</th>
        </tr>
        {rows_html}
      </table>
    </div>

  </div>
</div>


</div>
"""

            html += "</div>"



    for src in report["sources"]:
        if src.get("type") == "B":
            html += '<div class="page">'

            dist = src.get("dist", "")
            a_val = src.get("a", None)
            lower_val = src.get("lower", None)
            upper_val = src.get("upper", None)
            p_val = src.get("p", None)
            k_used = src.get("k_used", None)

            # формула для отображения
            if dist in ("Равномерное", "Прямоугольное"):
                if lower_val is not None and upper_val is not None:
                    formula = (
                        r"a = \frac{x_{\text{верх}} - x_{\text{низ}}}{2},\ "
                        r"u_B = \frac{a}{\sqrt{3}}"
                    )
                else:
                    formula = r"u_B = \frac{a}{\sqrt{3}}"

            elif dist == "Треугольное":
                if lower_val is not None and upper_val is not None:
                    formula = (
                        r"a = \frac{x_{\text{верх}} - x_{\text{низ}}}{2},\ "
                        r"u_B = \frac{a}{\sqrt{6}}"
                    )
                else:
                    formula = r"u_B = \frac{a}{\sqrt{6}}"

            elif dist == "Трапециевидное":
                if lower_val is not None and upper_val is not None:
                    formula = (
                        r"a = \frac{x_{\text{верх}} - x_{\text{низ}}}{2},\ "
                        r"u_B = a \cdot \sqrt{\frac{1+0.5^2}{6}}"
                    )
                else:
                    formula = r"u_B = a \cdot \sqrt{\frac{1+0.5^2}{6}}"

            elif dist == "Нормальное":
                if lower_val is not None and upper_val is not None:
                    formula = (
                        r"a = \frac{x_{\text{верх}} - x_{\text{низ}}}{2},\ "
                        r"u_B = \frac{a}{k}"
                    )
                else:
                    formula = r"u_B = \frac{a}{k}"

            elif dist in ("U-образное", "U-образный"):
                if lower_val is not None and upper_val is not None:
                    formula = (
                        r"a = \frac{x_{\text{верх}} - x_{\text{низ}}}{2},\ "
                        r"u_B = \frac{a}{\sqrt{2}}"
                    )
                else:
                    formula = r"u_B = \frac{a}{\sqrt{2}}"

            else:
                formula = ""



            unit = src.get("unit", "")
            value_num = src.get("value", 0)
            u_num = src.get("u", 0)

    

            # строка про интервал (для отчета)
            interval_line = ""
            if lower_val is not None and upper_val is not None:
                interval_line = f"Границы: {lower_val} … {upper_val}"
            else:
                if a_val is not None:
                    interval_line = f"Полуширина интервала a: {a_val}"

            # доп. строка k (для нормального)
            k_line = ""
            if dist == "Нормальное" and k_used is not None and p_val is not None:
                k_line = f"k = {k_used:.3f} (p = {p_val})"

            beta_line = ""
            if dist == "Трапециевидное" and src.get("beta") is not None:
                try:
                    beta_line = f"β = {float(src.get('beta')):.2f}"
                except:
                    beta_line = "β = 0.50"


            html += f"""
<div style="font-size:14pt; font-weight:bold; margin-bottom:14px;">
Источник стандартной неопределенности (тип B)
</div>

<div style="border:1px solid #cfcfcf; border-radius:12px; overflow:hidden; font-size:12pt;">
  <div style="background:#f2f2f2; padding:14px 18px; font-weight:bold;">
    Параметры источника
  </div>

  <div style="padding:18px;">

    <div style="display:grid; grid-template-columns: 220px 1fr; row-gap:10px; column-gap:10px;">
      <div><b>Переменная:</b></div><div><i>{src.get("symbol","")}</i></div>
      <div><b>Тип:</b></div><div><i>B</i></div>
      <div><b>Распределение:</b></div><div><i>{dist}</i></div>
      <div><b>Значение оценки:</b></div><div><i>{value_num:.3f} {unit}</i></div>
      <div><b>Стандартная неопределенность:</b></div><div><i>{u_num:.3f} {unit}</i></div>
      <div><b>Интервал:</b></div><div><i>{interval_line}</i></div>
    </div>

    <div style="height:18px;"></div>

    <div style="border:1px solid #cfcfcf; border-radius:12px; overflow:hidden; font-size:12pt;">
      <div style="background:#f2f2f2; padding:14px 18px; font-weight:bold;">
        Формула расчета
      </div>

      <div style="padding:18px; text-align:center;">
        $$ {formula} $$
        <div style="margin-top:10px; font-style:italic;">{k_line}</div>
        <div style="margin-top:6px; font-style:italic;">{beta_line}</div>
      </div>
    </div>

    <div style="margin-top:16px;">
      <b>Описание источника</b><br>
      <i style="display:block; text-align:justify;">{src.get("desc","")}</i>

    </div>

  </div>
</div>

</div>
"""




    # =============================
    # Страница: Матрица корреляции
    # =============================

    sources = report.get("sources", [])
    corr = report.get("corr", {})

    symbols_corr = [s.get("symbol","") for s in sources if s.get("symbol","")]
    symbols_corr = [s for s in symbols_corr if s.strip() != ""]

    html += '<div class="page">'

    html += """
<div style="font-size:14pt; font-weight:bold; margin-bottom:14px;">
Матрица корреляции источников неопределенности
</div>

<div style="border:1px solid #cfcfcf; border-radius:12px; overflow:hidden;">

  <div style="background:#f2f2f2; padding:10px 16px; font-weight:bold; font-size:13pt; text-align:left;">
    Описание корреляции
  </div>

  <div style="padding:10px 16px; text-align:justify; font-size:14pt; line-height:1.15; font-style:italic;">
    <p style="margin:0; text-indent:1.25cm;">
      Корреляция между различными источниками неопределенности рассмотрена.
      В расчете принято допущение об отсутствии корреляции между входными величинами
      (ρ<sub>ij</sub> = 0 при i ≠ j).
    </p>
  </div>

  <div style="padding:12px 16px 16px 16px;">
"""


    if len(symbols_corr) < 2:
        html += """
<div style="margin-top:12px; font-size:14pt; font-style:italic;">
Для единственного источника неопределенности корреляция не определяется.
</div>
"""

    else:
        html += """
<table border="1" cellpadding="8" cellspacing="0"
       style="
         border-collapse:collapse;
         margin:12px auto 0 auto;
         font-size:12pt;
         text-align:center;
       ">

<tr>
    <th style='width:50px; height:50px;'></th>
"""

        for s in symbols_corr:
            html += f"<th style='width:50px; height:50px;'>{s}</th>"
        html += "</tr>"


        def _key(a, b):
            a = (a or "").strip()
            b = (b or "").strip()
            return f"{a}|{b}" if a <= b else f"{b}|{a}"

        for si in symbols_corr:
            html += f"<tr><th style='width:50px; height:50px;'>{si}</th>"
            for sj in symbols_corr:
                if si == sj:
                    cell = "1"
                else:
                    try:
                        cell = f"{float(corr.get(_key(si, sj), 0.0)):.0f}"
                    except:
                        cell = "0"
                html += f"<td align='center' style='width:50px; height:50px;'>{cell}</td>"
            html += "</tr>"


        html += "</table>"

    html += """
  </div>
</div>
"""
    html += "</div>"
       

    # =============================
    # Страница: Бюджет неопределенности
    # =============================
    sources = report.get("sources", [])

    html += '<div class="page fullwidth budget-page">'
    html += """
<div style="border:1px solid #cfcfcf; border-radius:12px; overflow:hidden;">
  <div style="background:#f2f2f2; padding:10px 16px; font-weight:bold; font-size:13pt;">
    Бюджет неопределенности
  </div>
  <div style="padding:20px 22px 20px 22px; background:#ffffff;">
"""


    html += """
<table class="budget-table" border="1" width="100%" cellpadding="6" cellspacing="0"
       style="border-collapse:collapse; table-layout:auto; width:100%;">


<tr>
    <th class="vertical" style="width:5%;"><div>Переменная</div></th>
    <th class="vertical" style="width:5%;"><div>Единица<br>измерения</div></th>
    <th class="vertical" style="width:8%;"><div>Значение<br>оценки</div></th>
    <th class="vertical" style="width:5%;"><div>Интервал</div></th>
    <th class="vertical" style="width:5%;"><div>Тип<br>неопределенности</div></th>
    <th class="vertical" style="width:12%;"><div>Распределение<br>вероятностей</div></th>
    <th class="vertical" style="width:8%;"><div>Стандартная<br>неопределенность</div></th>
    <th class="vertical" style="width:5%;"><div>Степени<br>свободы</div></th>
    <th class="vertical" style="width:5%;"><div>Коэффициент<br>чувствительности</div></th>
    <th class="vertical" style="width:7%;"><div>Процентный вклад<br>неопределенности</div></th>
</tr>



"""


    total_u2 = sum((item.get("u", 0) ** 2) for item in sources)

    for item in sources:
        unit = item.get("unit", "")
        value = item.get("value", 0)
        u_val = item.get("u", 0)

        value_str = ""

        value_str = ""
        if isinstance(value, (int, float)):
            value_str = f"{value:.3f}"


        if value_str != "" and unit:
            value_str += f" {unit}"


        u_str = f"{u_val:.3f}"
        if unit:
            u_str += f" {unit}"

        w = ((u_val ** 2) / total_u2 * 100) if total_u2 != 0 else 0

        interval_str = ""
        if item.get("lower") is not None and item.get("upper") is not None:
            interval_str = f"{item.get('lower')} … {item.get('upper')}"
        elif item.get("a") is not None:
            interval_str = f"a = {item.get('a')}"

        dist_txt = "Прямоугольное" if item.get("dist") == "Равномерное" else item.get("dist","")

        # степени свободы
        if item.get("type") == "A":
            try:
                n_obs = len(item.get("observations", []))
                v_str = str(n_obs - 1) if n_obs > 1 else ""
            except:
                v_str = ""
        else:
            v_str = "∞"


        html += f"""
<tr>
    <td align="center">{item.get("symbol","")}</td>
    <td align="center">{item.get("unit","")}</td>
    <td align="center">{value_str}</td>
    <td align="center">{interval_str}</td>
    <td align="center">{item.get("type","")}</td>
    <td align="center">{dist_txt}</td>
    <td align="center">{u_str}</td>
    <td align="center">{v_str}</td>
    <td align="center">1</td>
    <td align="center">{w:.2f} %</td>
</tr>
"""




    html += """
    </table>
    """
    html += """
  </div>
</div>
"""


    # ----- Итоговые результаты (внизу страницы бюджета) ----- 
    html += f"""
<div style="margin-top:28px; font-size:10pt; line-height:1.35; text-align:left;">

  <div style="margin-bottom:10px;">
    <b>Суммарная стандартная неопределенность:</b><br>
    <span style="font-style:italic;">u</span><sub>c</sub> = {report["results"]["u_c"]:.3f} {report.get("sources", [{}])[0].get("unit", "")}
  </div>

  <div style="display:flex; gap:40px; align-items:flex-start; margin-bottom:10px;">

    <div style="flex:0 0 520px;">
      <b>Расширенная неопределенность:</b><br>
      <span style="font-style:italic;">U</span> = k &middot; <span style="font-style:italic;">u</span><sub>c</sub>
      = {report["results"]["k"]:.2f} &middot; {report["results"]["u_c"]:.3f}
      = {report["results"]["U"]:.2f} {report.get("sources", [{}])[0].get("unit", "")}
    </div>

    {("" if report["results"].get("U_rel") is None else f"""
    <div style="min-width:320px; margin-left:-180px;">
      <b>Относительная расширенная неопределенность:</b><br>
      U<sub>rel</sub> = {report["results"]["U_rel"]:.3f} %
    </div>
    """)}

  </div>

  <div>
    <b>Результат:</b><br>
    <span style="font-style:italic;">U</span> = &plusmn; {report["results"]["U"]:.2f} {report.get("sources", [{}])[0].get("unit", "")}
    (k = {report["results"]["k"]:.2f}; p = 95 %)
  </div>

</div>
"""



    html += f"""
<div style="display:flex; justify-content:space-between; align-items:flex-end; gap:40px; margin-top:26px;">

  <div style="display:flex; justify-content:flex-start; align-items:flex-end; gap:0;">

    <div style="width:420px; text-align:left;">

      <div style="margin-bottom:6px;">Расчет выполнил:</div>
      <div>
        <span style="display:inline-block; border-bottom:1px solid black; width:340px; padding-bottom:3px;">
          {report.get("fio","")}
        </span>
      </div>

      <div style="margin-top:22px; margin-bottom:2px;">Дата:</div>
      <div>
        <span style="display:inline-block; width:340px; border-bottom:1px solid black; padding-bottom:3px;"></span>
      </div>

    </div>

    <div style="width:260px; text-align:left; margin-left:30px;">

      <div style="margin-top:18px; text-align:left;">
  Подпись:
  <span style="display:inline-block; width:120px; border-bottom:1px solid black; margin-left:8px;"></span>
</div>


    </div>

  </div>

</div>
"""


    



    # =============================
    # Страница: Диаграмма Парето
    # =============================
    labels = report.get("pareto", {}).get("labels", [])
    values = report.get("pareto", {}).get("values", [])

    html += '<div class="page pareto-page">'
    html += """
<div style="border:1px solid #cfcfcf; border-radius:12px; overflow:hidden;">

  <div style="background:#f2f2f2; padding:10px 16px; font-weight:bold; font-size:13pt; text-align:center;">
    Диаграмма Парето
  </div>

  <div style="padding:14px 16px 16px 16px;">
    <div style="font-size:12pt; font-style:italic; text-align:center; margin-bottom:10px;">
      Вклады источников неопределенности в суммарную стандартную неопределенность (по u<sup>2</sup>), %
    </div>
"""



    if not values or not labels:
        html += """
    <div style="font-size:12pt; font-style:italic; text-align:center; padding:40px 0;">
      Нет данных для построения диаграммы.
    </div>
  </div>
</div>
"""
        html += "</div>"
    else:

        # размеры диаграммы
        svg_w = 2000
        svg_h = 980

        # поля
        left = 70
        top = 30
        right = 30
        bottom = 170

        plot_w = svg_w - left - right
        plot_h = svg_h - top - bottom

        # параметры столбиков
        n = len(values)
        gap = 18
        bar_w = int((plot_w - gap * (n - 1)) / n) if n > 0 else 10
        if bar_w < 18:
            bar_w = 18


        colors = [
            "#4E79A7",  # синий
            "#59A14F",  # зеленый
            "#F28E2B",  # оранжевый
            "#B07AA1",  # фиолетовый
            "#76B7B2",  # бирюзовый
            "#EDC948",  # желтый
            "#9C755F",  # коричневый
            "#BAB0AC"   # серый
        ]


        # собираем SVG
        svg = (
            f'<svg width="100%" viewBox="0 0 {svg_w} {svg_h}" '
            f'xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid none">'

        )


        # ось Y и сетка 0..100%
        svg += f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="black" stroke-width="2"/>'
        svg += f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="black" stroke-width="2"/>'

        for p in range(0, 101, 10):
            y = top + plot_h - (p / 100) * plot_h
            svg += f'<line x1="{left - 6}" y1="{y}" x2="{left}" y2="{y}" stroke="black" stroke-width="1"/>'
            svg += f'<text x="{left - 6}" y="{y + 12}" font-family="Times New Roman" font-size="34" font-weight="bold" text-anchor="end">{p}</text>'
            svg += f'<line x1="{left}" y1="{y}" x2="{left + plot_w}" y2="{y}" stroke="gray" stroke-dasharray="4,4" stroke-width="1"/>'

        # столбики
        x = left
        for lab, val in zip(labels, values):
            try:
                v = float(val)
            except:
                v = 0.0
            if v < 0:
                v = 0.0
            if v > 100:
                v = 100.0

            bar_h = (v / 100) * plot_h
            y0 = top + plot_h - bar_h

            # прямоугольник
            color = colors[(labels.index(lab)) % len(colors)]

            svg += (
                f'<rect x="{x}" y="{y0}" width="{bar_w}" height="{bar_h}" '
                f'fill="{color}" stroke="black" stroke-width="0.8" />'
            )


            # текст процента над столбиком
            svg += f'<text x="{x + bar_w/2}" y="{y0 - 14}" font-family="Times New Roman" font-size="42" font-weight="bold" text-anchor="middle">{v:.1f} %</text>'




            # подпись снизу
            svg += f'<text x="{x + bar_w/2}" y="{top + plot_h + 110}" font-family="Times New Roman" font-size="34" font-weight="bold" text-anchor="middle" dominant-baseline="middle">{lab}</text>'






            x += bar_w + gap

        svg += '</svg>'

        html += f"""
<div style="width:100%; margin-top:8px; margin-bottom:4px;">
  {svg}
</div>

  </div>
</div>
"""
        html += "</div>"







    html += """
    </body>
    </html>
    """

    return html


# =============================
# Диаграмма Парето
# =============================
def show_pareto():
    win = tk.Toplevel(root)
    win.title("Диаграмма Парето")
    win.geometry("600x400")
    win.columnconfigure(0, weight=1)
    win.rowconfigure(0, weight=1)

    canvas_height = 350
    canvas_width = 1200

    canvas = tk.Canvas(
        win,
        bg="white",
        height=canvas_height,
        width=canvas_width
    )
    canvas.grid(row=0, column=0, sticky="nsew")

    axis_left = 60
    axis_top = 20
    axis_bottom = canvas_height - 30
    axis_height = axis_bottom - axis_top

    canvas.create_line(
        axis_left,
        axis_top,
        axis_left,
        axis_bottom,
        width=2
    )

    for p in range(0, 101, 10):
        y = axis_bottom - (p / 100) * axis_height

        canvas.create_line(axis_left - 5, y, axis_left, y)
        canvas.create_text(axis_left - 25, y, text=str(p), font=("Arial", 9))

        canvas.create_line(
            axis_left,
            y,
            canvas_width - 20,
            y,
            dash=(3, 3),
            fill="gray"
        )

    if not pareto_values:
        return

    x = 80
    width = 40
    gap = 15
    bottom = canvas_height - 30

    for label, value in zip(pareto_labels, pareto_values):
        height = value / 100 * (bottom - 20)

        canvas.create_rectangle(
            x,
            bottom,
            x + width,
            bottom - height,
            fill="steelblue"
        )

        canvas.create_text(
            x + width / 2,
            bottom - height - 10,
            text=f"{value:.1f} %",
            font=("Arial", 9)
        )

        canvas.create_text(
            x + width / 2,
            bottom + 10,
            text=label,
            font=("Arial", 9)
        )

        x += width + gap

    canvas.configure(scrollregion=canvas.bbox("all"))

 


def show_budget():
    win = tk.Toplevel(root)
    win.title("Бюджет неопределенности")
    win.geometry("800x400")
    style = ttk.Style()

    style.configure(
        "Treeview",
        rowheight=28,
        bordercolor="black",
        relief="solid"
    )

    
    style.configure(
    "Treeview.Heading",
    font=("Arial", 10, "bold"),
    relief="solid"
)


    cols = ("symbol", "type", "u", "w")

    tree = ttk.Treeview(win, columns=cols, show="headings")

    tree.heading("symbol", text="Обозначение")
    tree.heading("type", text="Тип")
    tree.heading("u", text="u_i")
    tree.heading("w", text="Вклад, %")
    tree.column("symbol", anchor="center")
    tree.column("type", anchor="center")
    tree.column("u", anchor="center")
    tree.column("w", anchor="center")


    tree.pack(fill="both", expand=True)
    if not budget_data:
        return


    total_u2 = sum((item["u"] ** 2) for item in budget_data)

    for item in budget_data:
        w = (item["u"] ** 2) / total_u2 * 100 if total_u2 != 0 else 0
        unit = item.get("unit", "")
        u_str = ("{:.%df}" % DEC_U).format(item["u"])
        if unit:
            u_str += f" {unit}"

        tree.insert("", "end", values=(
            item.get("symbol", ""),
            item.get("type", ""),
            u_str,
            round(w, 2)
        ))


def choose_uncertainty_type():
    dialog = tk.Toplevel(root)
    dialog.title("Добавить неопределенность")
    dialog.geometry("300x160")
    dialog.resizable(False, False)

    dialog.update_idletasks()
    x = root.winfo_rootx() + (root.winfo_width() // 2) - (dialog.winfo_width() // 2)
    y = root.winfo_rooty() + (root.winfo_height() // 2) - (dialog.winfo_height() // 2)
    dialog.geometry(f"+{x}+{y}")


    dialog.grab_set()  # делаем окно модальным

    ttk.Label(
        dialog,
        text="Выберите тип стандартной неопределенности:",
        wraplength=260
    ).pack(pady=10)

    type_var = tk.StringVar(value="B")

    ttk.Radiobutton(
        dialog, text="Тип A",
        variable=type_var, value="A"
    ).pack(anchor="w", padx=20)

    ttk.Radiobutton(
        dialog, text="Тип B",
        variable=type_var, value="B"
    ).pack(anchor="w", padx=20)

    btn_frame = ttk.Frame(dialog)
    btn_frame.pack(pady=15)

    def on_ok():
        dialog.destroy()
        add_uncertainty_tab(type_var.get())

    def on_cancel():
        dialog.destroy()

    ttk.Button(btn_frame, text="ОК", command=on_ok).pack(side="left", padx=10)
    ttk.Button(btn_frame, text="Отмена", command=on_cancel).pack(side="left", padx=10)

def ask_save_before_exit():
    win = tk.Toplevel(root)
    win.title("Закрыть программу")
    win.resizable(False, False)
    win.grab_set()

    result = {"choice": "cancel"}

    ttk.Label(
        win,
        text="Вы хотите сохранить проект перед выходом?",
        font=("Times New Roman", 11)
    ).grid(row=0, column=0, columnspan=3, padx=16, pady=(14, 10), sticky="w")

    def choose_save():
        result["choice"] = "save"
        win.destroy()

    def choose_nosave():
        result["choice"] = "nosave"
        win.destroy()

    def choose_cancel():
        result["choice"] = "cancel"
        win.destroy()

    btn_save = ttk.Button(win, text="Сохранить", command=choose_save, width=14)
    btn_nosave = ttk.Button(win, text="Не сохранять", command=choose_nosave, width=14)
    btn_cancel = ttk.Button(win, text="Отмена", command=choose_cancel, width=14)

    btn_save.grid(row=1, column=0, padx=10, pady=(0, 14))
    btn_nosave.grid(row=1, column=1, padx=10, pady=(0, 14))
    btn_cancel.grid(row=1, column=2, padx=10, pady=(0, 14))

    win.protocol("WM_DELETE_WINDOW", choose_cancel)

    win.update_idletasks()
    x = root.winfo_rootx() + (root.winfo_width() // 2) - (win.winfo_width() // 2)
    y = root.winfo_rooty() + (root.winfo_height() // 2) - (win.winfo_height() // 2)
    win.geometry(f"+{x}+{y}")

    btn_save.focus_set()
    win.wait_window()

    return result["choice"]


def on_close_app():
    choice = ask_save_before_exit()

    if choice == "cancel":
        return

    if choice == "nosave":
        root.destroy()
        return

    # choice == "save"
    saved_path = save_project()
    if saved_path is None:
        # пользователь отменил выбор пути -> отменяем закрытие
        return

    messagebox.showinfo("Проект сохранён", f"Файл проекта сохранён:\n{saved_path}")
    root.destroy()


def save_project():
    data = {
        "k": results_data["k"],
        "tabs": []
    }

    for tab_id in notebook.tabs():
        tab = notebook.nametowidget(tab_id)
        
        # пропускаем вкладку результатов
        if not hasattr(tab, "type_var"):
            continue


        tab_data = {
            "type": tab.type_var.get(),
            "symbol": tab.symbol_entry.get(),
            "unit": tab.unit_entry.get(),
            "desc": tab.desc_text.get("1.0", "end").strip()
        }

        if tab.type_var.get() == "A":
            values = []
            for e in tab.observation_entries:
                values.append(e.get())
            tab_data["observations"] = values

        else:
            tab_data["distribution"] = tab.dist_var.get()
            tab_data["interval_mode"] = tab.interval_mode.get()
            tab_data["center"] = tab.center_entry.get()
            tab_data["a"] = tab.a_entry.get()
            tab_data["lower"] = tab.lower_entry.get()
            tab_data["upper"] = tab.upper_entry.get()
            tab_data["p"] = tab.conf_var.get()

        data["tabs"].append(tab_data)

    file_path = filedialog.asksaveasfilename(
        defaultextension=".json",
        filetypes=[("Scale Pro project", "*.json")]
    )

    if not file_path:
        return None


    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    return file_path

def load_example_project():
    names = list(EMBEDDED_EXAMPLES.keys())

    if not names:
        messagebox.showinfo("Примеры", "Встроенные примеры не заданы")
        return

    win = tk.Toplevel(root)
    win.title("Примеры расчетов")
    win.resizable(False, False)
    win.grab_set()

    ttk.Label(
        win,
        text="Выберите пример проекта:",
        font=("Times New Roman", 11)
    ).pack(padx=14, pady=(14, 6), anchor="w")

    lb = tk.Listbox(win, width=40, height=10, font=("Times New Roman", 11))
    lb.pack(padx=14, pady=(0, 10), fill="both")

    for name in names:
        lb.insert("end", name)

    def load_selected():
        sel = lb.curselection()
        if not sel:
            return

        name = names[sel[0]]
        data = copy.deepcopy(EMBEDDED_EXAMPLES[name])
        load_project_from_data(data)
        win.destroy()

    ttk.Button(
        win,
        text="Загрузить",
        command=load_selected
    ).pack(padx=14, pady=(0, 14))

    lb.bind("<Double-Button-1>", lambda e: load_selected())

    
def load_project_from_data(data: dict):
    # очистка всех вкладок
    for tab_id in notebook.tabs()[:]:
        notebook.forget(tab_id)

    # восстановление вкладок
    for tab_data in data.get("tabs", []):
        u_type = tab_data.get("type", "A")
        add_uncertainty_tab(u_type)

        tab_id = notebook.tabs()[-1]
        tab = notebook.nametowidget(tab_id)

        # общие данные
        tab.symbol_entry.insert(0, tab_data.get("symbol", ""))
        tab.unit_entry.insert(0, tab_data.get("unit", ""))
        tab.desc_text.insert("1.0", tab_data.get("desc", ""))

        title = format_tab_title(tab.symbol_entry.get())
        notebook.tab(tab, text=title)

        if u_type == "A":
            observations = tab_data.get("observations", [])
            n = len(observations)

            tab.type_a_frame.pack(fill="x", padx=10, pady=10)

            # 1. записываем n
            for child in tab.type_a_frame.winfo_children():
                if isinstance(child, ttk.Frame):
                    for sub in child.winfo_children():
                        if isinstance(sub, ttk.Entry):
                            sub.delete(0, tk.END)
                            sub.insert(0, str(n))
                            break

            # 2. нажимаем "Создать наблюдения"
            for child in tab.type_a_frame.winfo_children():
                if isinstance(child, ttk.Frame):
                    for sub in child.winfo_children():
                        if isinstance(sub, ttk.Button):
                            sub.invoke()
                            break

            # 3. вставляем значения
            for e, val in zip(tab.observation_entries, observations):
                e.insert(0, val)

        else:
            tab.type_b_frame.pack(fill="x", padx=10, pady=10)

            tab.dist_var.set(tab_data.get("distribution", "Равномерное"))
            tab.interval_mode.set(tab_data.get("interval_mode", "center"))

            tab.center_entry.delete(0, tk.END)
            tab.a_entry.delete(0, tk.END)
            tab.lower_entry.delete(0, tk.END)
            tab.upper_entry.delete(0, tk.END)

            tab.center_entry.insert(0, tab_data.get("center", ""))
            tab.a_entry.insert(0, tab_data.get("a", ""))
            tab.lower_entry.insert(0, tab_data.get("lower", ""))
            tab.upper_entry.insert(0, tab_data.get("upper", ""))

            tab.conf_var.set(tab_data.get("p", "0.9545"))



        
def load_project():
    file_path = filedialog.askopenfilename(
        filetypes=[("Scale Pro project", "*.json")]
    )

    if not file_path:
        return

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # очистка всех вкладок
    for tab_id in notebook.tabs()[:]:
        notebook.forget(tab_id)


    # восстановление k
    

    # восстановление вкладок
    for tab_data in data.get("tabs", []):
        u_type = tab_data.get("type", "A")
        add_uncertainty_tab(u_type)

        tab_id = notebook.tabs()[-1]
        tab = notebook.nametowidget(tab_id)

        # общие данные
        tab.symbol_entry.insert(0, tab_data.get("symbol", ""))
        tab.unit_entry.insert(0, tab_data.get("unit", ""))
        tab.desc_text.insert("1.0", tab_data.get("desc", ""))

        title = format_tab_title(tab.symbol_entry.get())
        notebook.tab(tab, text=title)

        if u_type == "A":
            observations = tab_data.get("observations", [])
            n = len(observations)

            tab.type_a_frame.pack(fill="x", padx=10, pady=10)

            # 1. записываем n
            for child in tab.type_a_frame.winfo_children():
                if isinstance(child, ttk.Frame):
                    for sub in child.winfo_children():
                        if isinstance(sub, ttk.Entry):
                            sub.delete(0, tk.END)
                            sub.insert(0, str(n))
                            break

            # 2. нажимаем "Создать наблюдения"
            for child in tab.type_a_frame.winfo_children():
                if isinstance(child, ttk.Frame):
                    for sub in child.winfo_children():
                        if isinstance(sub, ttk.Button):
                            sub.invoke()
                            break

            # 3. вставляем значения
            for e, val in zip(tab.observation_entries, observations):
                e.insert(0, val)


        else:
            tab.type_b_frame.pack(fill="x", padx=10, pady=10)

            tab.dist_var.set(tab_data.get("distribution", "Равномерное"))
            tab.interval_mode.set(tab_data.get("interval_mode", "center"))

            tab.center_entry.delete(0, tk.END)
            tab.a_entry.delete(0, tk.END)
            tab.lower_entry.delete(0, tk.END)
            tab.upper_entry.delete(0, tk.END)

            tab.center_entry.insert(0, tab_data.get("center", ""))
            tab.a_entry.insert(0, tab_data.get("a", ""))
            tab.lower_entry.insert(0, tab_data.get("lower", ""))
            tab.upper_entry.insert(0, tab_data.get("upper", ""))

            tab.conf_var.set(tab_data.get("p", "0.9545"))

def mark_error(widget):
    try:
        widget.config(
            highlightthickness=2,
            highlightbackground="red",
            highlightcolor="red"
        )
    except:
        pass


def clear_error(widget):
    try:
        widget.config(
            highlightthickness=0
        )
    except:
        pass

LICENSE_OK = False

if not simple_license_gate():
    raise SystemExit



if __name__ == "__main__":
    root = tk.Tk()

    try:
        ico_path = resource_path("scale_pro.ico")
        if os.path.exists(ico_path):
            root.iconbitmap(ico_path)
    except Exception:
        pass


    style = ttk.Style()

    # --- ТЕМА (делает ttk современнее) ---
    try:
        style.theme_use("clam")
    except:
        pass

    # --- БАЗОВЫЕ ШРИФТЫ/ЦВЕТА ---
    APP_FONT = ("Segoe UI", 10)          # можно оставить Times, но Segoe выглядит “Windows-но”
    APP_FONT_BOLD = ("Segoe UI", 10, "bold")
    TITLE_FONT = ("Segoe UI", 14, "bold")

    BG = "#F5F6F8"        # фон окна
    CARD = "#FFFFFF"      # фон “карточек”
    BORDER = "#D0D4DA"    # границы
    ACCENT = "#2F6FED"    # акцент

    root.configure(bg=BG)

    style.configure(".", font=APP_FONT)
    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG)

    # --- Labelframe как “карточка” ---
    style.configure("TLabelframe", background=CARD, bordercolor=BORDER, relief="solid")
    style.configure("TLabelframe.Label", background=BG, font=APP_FONT_BOLD)

    # --- Notebook вкладки ---
    style.configure("TNotebook", background=BG, borderwidth=0)
    style.configure("TNotebook.Tab", padding=(12, 6), font=APP_FONT)
    style.map("TNotebook.Tab",
              background=[("selected", CARD), ("active", "#ECEFF3")])

    # --- КНОПКИ ---
    style.configure("TButton", padding=(12, 8))

    style.configure(
        "Primary.TButton",
        font=APP_FONT_BOLD,
        padding=(14, 10)
    )
    style.map(
        "Primary.TButton",
        background=[("active", "#2459C7")],
        foreground=[("active", "white")]
    )

    # твой зеленый стиль оставим, но тоже сделаем “ровным”
    style.configure(
        "Green.TButton",
        font=APP_FONT_BOLD,
        padding=(14, 10)
    )
    style.map(
        "Green.TButton",
        background=[("active", "#45a049")],
        foreground=[("active", "white")]
    )

    style.configure(
        "Secondary.TButton",
        font=APP_FONT_BOLD,
        padding=(14, 10)
    )

    style.map(
        "Secondary.TButton",
        background=[
            ("!disabled", "#E9EDF2"),
            ("active", "#DDE6F3"),
            ("pressed", "#CFD9E8")
        ],
        foreground=[
            ("!disabled", "#1F2937"),
            ("disabled", "#9AA4B2")
        ]
    )


    style.configure(
        "Green.TButton",
        font=("Times New Roman", 12, "bold"),
        padding=(12, 6)
    )
    style.map(
        "Green.TButton",
        background=[("active", "#45a049")],
        foreground=[("active", "white")]
    )


    bottom_container = ttk.Frame(root)
    bottom_container.pack(fill="x")

    menu_bar = tk.Menu(root)
    root.config(menu=menu_bar)

    file_menu = tk.Menu(menu_bar, tearoff=0)
    menu_bar.add_cascade(label="Файл", menu=file_menu)

    file_menu.add_command(
        label="Сохранить проект",
        accelerator="Ctrl+S",
        command=save_project
    )

    file_menu.add_command(
        label="Загрузить проект",
        accelerator="Ctrl+O",
        command=load_project
    )

    file_menu.add_command(
        label="Примеры проектов",
        command=load_example_project
    )


    file_menu.add_command(
        label="Выход",
        command=on_close_app
    )

    calc_menu = tk.Menu(menu_bar, tearoff=0)
    menu_bar.add_cascade(label="Расчет", menu=calc_menu)

    calc_menu.add_command(
        label="Рассчитать",
        command=calculate_and_show_results
    )


    view_menu = tk.Menu(menu_bar, tearoff=0)
    menu_bar.add_cascade(label="Вид", menu=view_menu)

    view_menu.add_command(
        label="Бюджет неопределенности",
        command=show_budget
    )

    help_menu = tk.Menu(menu_bar, tearoff=0)
    menu_bar.add_cascade(label="Справка", menu=help_menu)

    def show_about():
        messagebox.showinfo(
            "О программе",
            "ПО Scale Pro\nРасчет неопределенности измерений по GUM"
        )

    help_menu.add_command(
        label="О программе",
        command=show_about
    )

    root.title("Scale Pro — расчет неопределенности измерений")
    root.geometry("1500x820")
    root.protocol("WM_DELETE_WINDOW", on_close_app)


    def _ctrl_pressed(event) -> bool:
        # На Windows Ctrl обычно 0x0004, но на всякий случай проверяем оба варианта
        return (event.state & 0x0004) != 0 or (event.state & 0x0001) != 0

    def on_ctrl_global(event):
        if not _ctrl_pressed(event):
            return None

        # Windows keycodes:
        # S = 83
        # O = 79
        # D = 68


        keycode = event.keycode

        # Ctrl+S
        if keycode == 83:
            # Ctrl+Shift+S
            if (event.state & 0x0001) != 0:
                build_report()
            else:
                save_project()
            return "break"

        # Ctrl+O
        if keycode == 79:
            load_project()
            return "break"

        # Ctrl+D — добавить неопределенность
        if keycode == 68:
            choose_uncertainty_type()
            return "break"


        return None


    def _focus_widget():
        try:
            return root.focus_get()
        except:
            return None

    def _send_virtual(event_name: str):
        w = _focus_widget()
        if w is None:
            return
        try:
            w.event_generate(event_name)
        except:
            pass

    def on_ctrl_key(event):
        ch = event.char
        if not ch:
            return None

        code = ord(ch)

        # Ctrl+C / Ctrl+V / Ctrl+X / Ctrl+A / Ctrl+Z / Ctrl+Y (не зависят от раскладки)
        if code == 3:   # Ctrl+C
            _send_virtual("<<Copy>>")
            return "break"
        if code == 22:  # Ctrl+V
            _send_virtual("<<Paste>>")
            return "break"
        if code == 24:  # Ctrl+X
            _send_virtual("<<Cut>>")
            return "break"
        if code == 1:   # Ctrl+A
            _send_virtual("<<SelectAll>>")
            return "break"
        if code == 26:  # Ctrl+Z
            _send_virtual("<<Undo>>")
            return "break"
        if code == 25:  # Ctrl+Y
            _send_virtual("<<Redo>>")
            return "break"

        # Ctrl+S / Ctrl+O — команды приложения
        if code == 19:  # Ctrl+S
            # если зажат Shift — это Ctrl+Shift+S (отчет)
            if (event.state & 0x0001) != 0:
                build_report()
            else:
                save_project()
            return "break"

        if code == 15:  # Ctrl+O
            load_project()
            return "break"

        # Ctrl+D — добавить неопределенность
        if code == 4:  # Ctrl+D
            choose_uncertainty_type()
            return "break"


        return None


    def on_ctrl_s_shift(event):
        # Ctrl+Shift+S — сформировать отчет
        build_report()
        return "break"

    def install_ctrl_shortcuts():
      

        # 1) убираем стандартные Ctrl+... у Entry / Text (они и дают второй "паст")
        for cls in ("Entry", "TEntry", "Text"):
            root.unbind_class(cls, "<Control-v>")
            root.unbind_class(cls, "<Control-V>")
            root.unbind_class(cls, "<Control-c>")
            root.unbind_class(cls, "<Control-C>")
            root.unbind_class(cls, "<Control-x>")
            root.unbind_class(cls, "<Control-X>")
            root.unbind_class(cls, "<Control-a>")
            root.unbind_class(cls, "<Control-A>")
            root.unbind_class(cls, "<Control-z>")
            root.unbind_class(cls, "<Control-Z>")
            root.unbind_class(cls, "<Control-y>")
            root.unbind_class(cls, "<Control-Y>")

        # 2) теперь ставим наш обработчик на уровень классов (раньше он был bind_all и срабатывал вторым)
        for cls in ("Entry", "TEntry", "Text"):
            root.bind_class(cls, "<Control-KeyPress>", on_ctrl_key)

    # Включаем хоткеи
    install_ctrl_shortcuts()
    root.bind("<KeyPress>", on_ctrl_global)




    root.bind("<F5>", on_f5)
    root.bind("<F6>", lambda e: build_report())



    # =============================
    # НОВАЯ КОМПОНОВКА (grid)
    # =============================
    app = ttk.Frame(root)
    app.pack(fill="both", expand=True)

    app.grid_rowconfigure(1, weight=1)
    app.grid_columnconfigure(1, weight=1)

    # ---------- ШАПКА ----------
    header = ttk.Frame(app)
    header.grid(row=0, column=0, columnspan=3, sticky="ew", padx=12, pady=(10, 6))
    header.grid_columnconfigure(1, weight=1)

    header.grid_columnconfigure(0, weight=1)
    header.grid_columnconfigure(2, weight=1)

    title_lbl = ttk.Label(
        header,
        text="Scale Pro",
        font=("Segoe UI", 20, "bold"),
        anchor="center"
    )
    title_lbl.grid(row=0, column=1)


    # ---------- ЛЕВАЯ ПАНЕЛЬ (команды) ----------
    left_panel = ttk.Frame(app)
    left_panel.grid(row=1, column=0, sticky="nsw", padx=(12, 8), pady=(0, 10))

    left_panel_title = ttk.Label(left_panel, text="Команды", font=("Segoe UI", 10, "bold"))
    left_panel_title.pack(anchor="w", pady=(0, 8))

    left_buttons = ttk.Frame(left_panel)
    left_buttons.pack(fill="x")

    # ---------- ЦЕНТР (вкладки) ----------
    center_panel = ttk.Frame(app)
    center_panel.grid(row=1, column=1, sticky="nsew", padx=8, pady=(0, 10))
    center_panel.grid_rowconfigure(0, weight=1)
    center_panel.grid_columnconfigure(0, weight=1)
    notebook = ttk.Notebook(center_panel)
    notebook.grid(row=0, column=0, sticky="nsew")



    # ---------- ПРАВАЯ ПАНЕЛЬ (действия после расчета) ----------
    right_panel = ttk.Frame(app)
    right_panel.grid(row=1, column=2, sticky="nse", padx=(8, 12), pady=(0, 10))

    right_panel_title = ttk.Label(right_panel, text="Действия", font=("Segoe UI", 10, "bold"))
    right_panel_title.pack(anchor="w", pady=(0, 8))

    right_buttons = ttk.Frame(right_panel)
    right_buttons.pack(fill="x")

    # по умолчанию скрываем правую панель (появится после расчета)
    right_panel.grid_remove()

    # ---------- НИЖНЯЯ СТРОКА СТАТУСА ----------
    status_bar = ttk.Frame(app)
    status_bar.grid(row=2, column=0, columnspan=3, sticky="ew", padx=12, pady=(0, 10))
    status_bar.grid_columnconfigure(0, weight=1)

    status_var = tk.StringVar(value="Готово")
    status_lbl = ttk.Label(status_bar, textvariable=status_var, font=("Segoe UI", 9))
    status_lbl.grid(row=0, column=0, sticky="w")



    # Общая ширина кнопок (в символах)
    BTN_W = 30

    # --- СЛЕВА ---
    btn_add = ttk.Button(
        left_buttons,
        text="Добавить неопределенность (Ctrl+D)",
        command=choose_uncertainty_type,
        width=BTN_W,
        style="Primary.TButton"
    )


    btn_add.pack(pady=(0, 8), fill="x")

    btn_urel = ttk.Button(
        left_buttons,
        text="Рассчитать в процентах",
        command=open_u_rel_dialog,
        style="Secondary.TButton",
        width=BTN_W
    )


    btn_urel.pack_forget()


    btn_calc = ttk.Button(
        left_buttons,
        text="Рассчитать (F5)",
        command=calculate_and_show_results,
        style="Green.TButton",
        width=BTN_W
    )
    btn_calc.pack(pady=(0, 8), fill="x")

    # --- СПРАВА ---
    btn_budget = ttk.Button(
        right_buttons,
        text="Бюджет неопределенности",
        command=show_budget,
        style="Secondary.TButton",
        width=BTN_W
    )

    btn_budget.pack(pady=(0, 8), fill="x")

    btn_pareto = ttk.Button(
        right_buttons,
        text="Диаграмма Парето",
        command=show_pareto,
        style="Secondary.TButton",
        width=BTN_W
    )
    btn_pareto.pack(pady=(0, 8), fill="x")


    btn_report = ttk.Button(
        right_buttons,
        text="Сформировать отчёт (F6)",
        command=open_report_pdf,
        style="Green.TButton",
        width=BTN_W
    )
    btn_report.pack(pady=(0, 8), fill="x")



    def set_postcalc_buttons_visible(visible: bool):
        if visible:
            # показываем правую панель целиком
            try:
                right_panel.grid()
            except:
                pass

            # показываем кнопку Urel под "Рассчитать (F5)"
            btn_urel.pack(after=btn_calc, pady=(0, 8), fill="x")

            try:
                status_var.set("Расчет выполнен")
            except:
                pass
        else:
            # прячем правую панель и кнопку Urel
            try:
                right_panel.grid_remove()
            except:
                pass

            btn_urel.pack_forget()

            try:
                status_var.set("Готово")
            except:
                pass




    def format_tab_title(name, min_len=10):
        name = name.strip()
        if not name:
            return "Неопределенность"

        if len(name) < min_len:
            pad = min_len - len(name)
            left = pad // 2
            right = pad - left
            return " " * left + name + " " * right

        return name



    # =============================
    # Добавление вкладки
    # =============================
    def add_uncertainty_tab(u_type):
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Неопределенность")
        notebook.select(tab)

        # ---------- Общие данные ----------
        common = ttk.LabelFrame(tab, text="Общие данные")
        common.pack(fill="x", padx=10, pady=10)

        common.columnconfigure(0, weight=0)
        common.columnconfigure(1, weight=0)
        common.columnconfigure(2, weight=0)
        common.columnconfigure(3, weight=0)
        common.columnconfigure(4, weight=1)  # растягиваемая пустота


        # сетка: 4 колонки
        common.columnconfigure(1, weight=0)
        common.columnconfigure(3, weight=0)

        # ---------- Кнопка закрытия вкладки ----------
        def close_tab():
            answer = messagebox.askyesno(
                "Закрыть вкладку",
                "Вы уверены, что хотите закрыть вкладку?\nВсе данные будут удалены."
            )
            if answer:
                notebook.forget(tab)

        close_btn = ttk.Button(
            common,
            text="✖ Закрыть вкладку",
            command=close_tab
        )
        close_btn.grid(row=0, column=4, padx=10, pady=5, sticky="ne")

        # ---------- Поля ввода (в одну строку) ----------
        ttk.Label(common, text="Условное обозначение:").grid(
            row=1, column=0, sticky="w", padx=(5, 2)
        )

        tab.symbol_entry = ttk.Entry(common, width=15, justify="center")
        tab.symbol_entry.grid(row=1, column=1, padx=(0, 15), sticky="w")

        ttk.Label(common, text="Единица измерения:").grid(
            row=1, column=2, sticky="w", padx=(5, 2)
        )

        tab.unit_entry = ttk.Entry(common, width=10, justify="center")
        tab.unit_entry.grid(row=1, column=3, padx=(0, 5), sticky="w")

        # ---------- Описание ----------
        ttk.Label(common, text="Описание источника неопределенности:").grid(
            row=2, column=0, sticky="nw", padx=5, pady=5
        )

        tab.desc_text = tk.Text(common, height=3, width=50)
        tab.desc_text.grid(row=2, column=1, columnspan=3, padx=5, pady=5, sticky="ew")




        def update_tab_title(event=None):
            title = format_tab_title(tab.symbol_entry.get())
            notebook.tab(tab, text=title)
            
        tab.symbol_entry.bind("<KeyRelease>", update_tab_title)
        tab.symbol_entry.bind("<FocusOut>", update_tab_title)
        tab.symbol_entry.bind("<Return>", update_tab_title)




        # ---------- Тип ----------
        tab.type_var = tk.StringVar(value=u_type)

        # ---------- Тип A ----------
        tab.type_a_frame = build_type_a_block(tab)

        # ---------- Тип B ----------
        tab.type_b_frame = build_type_b_block(tab)

        # ---------- Показ нужного блока ----------
        if u_type == "A":
            tab.type_a_frame.pack(fill="x", padx=10, pady=10)
        else:
            tab.type_b_frame.pack(fill="x", padx=10, pady=10)


    # =============================
    # Тип A
    # =============================
    def build_type_a_block(parent):
        lf = ttk.LabelFrame(parent, text="Оценка стандартной неопределенности (тип A)")

        # ---------- Строка управления количеством наблюдений ----------
        control_frame = ttk.Frame(lf)
        control_frame.grid(row=0, column=0, pady=5, sticky="w")

        ttk.Label(control_frame, text="Количество наблюдений n:").grid(
            row=0, column=0, padx=(0, 5)
        )

        n_entry = ttk.Entry(control_frame, width=10, justify="center")
        n_entry.grid(row=0, column=1, padx=(0, 15))

        # ---------- Таблица наблюдений ----------
        obs_frame = ttk.Frame(lf)
        obs_frame.grid(row=1, column=0, pady=5, sticky="w")

        parent.observation_entries = []

        def create_observations():
            for w in obs_frame.winfo_children():
                w.destroy()
            parent.observation_entries.clear()

            try:
                n = int(n_entry.get())
            except ValueError:
                return

            for i in range(n):
                ttk.Label(obs_frame, text=str(i + 1)).grid(row=i, column=0, padx=5)
                e = ttk.Entry(obs_frame, width=15, justify="center")
                e.grid(row=i, column=1, padx=5)
                parent.observation_entries.append(e)

        ttk.Button(
            control_frame,
            text="Создать наблюдения",
            command=create_observations
        ).grid(row=0, column=2)


        

        return lf


    # =============================
    # Тип B
    # =============================
    def build_type_b_block(parent):
        lf = ttk.LabelFrame(parent, text="Оценка стандартной неопределенности (тип B)")

        # ========================
        # Распределение
        # ========================
        ttk.Label(lf, text="Распределение вероятности:").grid(
            row=0, column=0, sticky="w", padx=5, pady=5
        )

        parent.dist_var = tk.StringVar(value="Прямоугольное")

        ttk.Combobox(
            lf,
            textvariable=parent.dist_var,
                    values=[
                "Нормальное",
                "Прямоугольное",
                "Треугольное",
                "Трапециевидное",
                "U-образное"
            ],

            state="readonly",
            width=20
        ).grid(row=0, column=1, sticky="w", padx=5, pady=5)

        # ========================
        # Способ задания интервала
        # ========================
        ttk.Label(lf, text="Задание интервала:").grid(
            row=1, column=0, sticky="w", padx=5, pady=10
        )

        parent.interval_mode = tk.StringVar(value="center")

        ttk.Radiobutton(
            lf, text="Центр и полуширина",
            variable=parent.interval_mode, value="center"
        ).grid(row=1, column=1, sticky="w")

        ttk.Radiobutton(
            lf, text="Нижняя и верхняя граница",
            variable=parent.interval_mode, value="bounds"
        ).grid(row=1, column=2, sticky="w")

        # ========================
        # Блок: центр и полуширина
        # ========================
        # ========================
        # Центр, полуширина и уровень доверия — одна строка
        # ========================
        params_frame = ttk.Frame(lf)

        center_label = ttk.Label(params_frame, text="Центр интервала x0:")
        center_label.grid(

            row=0, column=0, sticky="w", padx=(0, 5)
        )
        parent.center_entry = ttk.Entry(params_frame, width=12, justify="center")
        parent.center_entry.grid(row=0, column=1, padx=(0, 15))

        a_label = ttk.Label(params_frame, text="Полуширина интервала a:")
        a_label.grid(

            row=0, column=2, sticky="w", padx=(0, 5)
        )
        parent.a_entry = ttk.Entry(params_frame, width=12, justify="center")
        parent.a_entry.grid(row=0, column=3, padx=(0, 15))

        conf_label = ttk.Label(params_frame, text="Уровень доверия p:")
        conf_label.grid(row=0, column=4, sticky="w", padx=(0, 5))

        
        parent.conf_var = tk.StringVar(value="0.9545")
        conf_combo = ttk.Combobox(
            params_frame,
            textvariable=parent.conf_var,
            values=["0.90", "0.95", "0.9545", "0.99", "0.9973"],
            state="readonly",
            width=10,
            justify="center"
        )
        conf_combo.grid(row=0, column=5)
        # --- поля для режима "Нижняя и верхняя граница" (в той же строке) ---
        lower_label = ttk.Label(params_frame, text="Нижняя граница:")
        parent.lower_entry = ttk.Entry(params_frame, width=12, justify="center")

        upper_label = ttk.Label(params_frame, text="Верхняя граница:")
        parent.upper_entry = ttk.Entry(params_frame, width=12, justify="center")

        # сразу размещаем на тех же позициях, и сразу прячем (чтобы не мешали "Центр/Полуширина")
        lower_label.grid(row=0, column=0, sticky="w", padx=(0, 5))
        parent.lower_entry.grid(row=0, column=1, padx=(0, 15))

        upper_label.grid(row=0, column=2, sticky="w", padx=(0, 5))
        parent.upper_entry.grid(row=0, column=3, padx=(0, 15))

        lower_label.grid_remove()
        parent.lower_entry.grid_remove()
        upper_label.grid_remove()
        parent.upper_entry.grid_remove()


        def update_visibility(*args):
            # строка параметров всегда в одном месте
            params_frame.grid(row=2, column=0, columnspan=3, sticky="w", padx=5, pady=5)

            # прячем все элементы строки
            center_label.grid_remove()
            parent.center_entry.grid_remove()
            a_label.grid_remove()
            parent.a_entry.grid_remove()

            lower_label.grid_remove()
            parent.lower_entry.grid_remove()
            upper_label.grid_remove()
            parent.upper_entry.grid_remove()

            # показываем нужные поля по режиму
            mode = parent.interval_mode.get()

            if mode == "center":
                center_label.grid()
                parent.center_entry.grid()
                a_label.grid()
                parent.a_entry.grid()

            if mode == "bounds":
                lower_label.grid()
                parent.lower_entry.grid()
                upper_label.grid()
                parent.upper_entry.grid()

            # уровень доверия p
            if parent.dist_var.get() == "Нормальное":
                conf_label.grid()
                conf_combo.grid()
            else:
                conf_label.grid_remove()
                conf_combo.grid_remove()

            




        parent.interval_mode.trace_add("write", update_visibility)
        parent.dist_var.trace_add("write", update_visibility)

        update_visibility()


        return lf

    try:
        print("RUNNING FILE:", __file__)
        root.mainloop()

    except Exception:
        try:
            with open(CRASH_LOG_FILE, "w", encoding="utf-8") as f:
                f.write(traceback.format_exc())
        except:
            pass
        try:
            messagebox.showerror(
                "Scale Pro — ошибка запуска",
                "Программа завершилась с ошибкой.\n"
                f"Лог сохранён в:\n{CRASH_LOG_FILE}"
            )
        except:
            pass
        raise

