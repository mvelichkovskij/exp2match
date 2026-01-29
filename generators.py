"""
Генератор математических заданий для устного счёта.
Содержит ООП-архитектуру с базовым классом и реализацией 12 типов заданий.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
import random
from typing import List, Dict, Any
import json


@dataclass
class Task:
    """
    Структура математического задания.
    
    Поля:
        theme: Тема задания (например, "Устный счёт")
        type: Тип задания (например, "Сложение двузначных чисел")
        id: Уникальный идентификатор в формате DDMMYYYYHHMMSSN
        problem_latex: Условие задачи в формате LaTeX
        answer_latex: Ответ в формате LaTeX
        solution_latex: Пошаговое решение в формате LaTeX
    """
    theme: str
    type: str
    id: str
    problem_latex: str
    answer_latex: str
    solution_latex: str

    def to_dict(self) -> Dict[str, Any]:
        """Преобразует задание в словарь для сериализации в JSON."""
        return {
            "theme": self.theme,
            "type": self.type,
            "id": self.id,
            "problem_latex": self.problem_latex,
            "answer_latex": self.answer_latex,
            "solution_latex": self.solution_latex
        }


def generate_id(task_number: int) -> str:
    """
    Генерирует уникальный идентификатор задания в формате DDMMYYYYHHMMSSN.
    
    Аргументы:
        task_number: Порядковый номер задания в текущей генерации (начиная с 1)
    
    Возвращает:
        Строка с уникальным ID.
    
    Примеры:
        29.01.2026 14:10:11, задание №1  → "290120261410111"
        29.01.2026 14:10:11, задание №12 → "2901202614101112"
    """
    now = datetime.now()
    date_part = now.strftime("%d%m%Y%H%M%S")
    return f"{date_part}{task_number}"


class BaseTaskGenerator(ABC):
    """
    Абстрактный базовый класс для генераторов математических заданий.
    
    Обеспечивает:
        - Единый интерфейс генерации
        - Механизм повторных попыток при неудачной генерации
        - Валидацию заданий
    """
    
    def __init__(self, theme: str):
        """
        Инициализирует генератор с указанной темой.
        
        Аргументы:
            theme: Тема заданий (например, "Устный счёт")
        """
        self.theme = theme
    
    @abstractmethod
    def generate(self, count: int) -> List[Task]:
        """
        Генерирует указанное количество заданий.
        
        Аргументы:
            count: Количество заданий для генерации
            
        Возвращает:
            Список объектов Task.
        """
        pass
    
    def _generate_with_retry(self, generator_func, max_attempts: int = 10) -> Task:
        """
        Генерирует одно задание с механизмом повторных попыток.
        
        Аргументы:
            generator_func: Функция, генерирующая задание
            max_attempts: Максимальное количество попыток
            
        Возвращает:
            Валидное задание типа Task.
            
        Исключения:
            RuntimeError: Если не удалось сгенерировать задание за отведённое число попыток
        """
        for attempt in range(max_attempts):
            try:
                task = generator_func()
                # Базовая валидация: все поля должны быть непустыми
                if all([task.problem_latex, task.answer_latex, task.solution_latex]):
                    return task
            except (AssertionError, ValueError, ZeroDivisionError) as e:
                # Логирование ошибки можно добавить при необходимости
                continue
        
        raise RuntimeError(f"Не удалось сгенерировать задание после {max_attempts} попыток")


class MentalArithmeticGenerator(BaseTaskGenerator):
    """
    Генератор заданий по устному счёту (12 типов заданий).
    
    Реализует все типы заданий с обязательной валидацией на решаемость.
    """
    
    def __init__(self):
        super().__init__(theme="Устный счёт")
        # Словарь с описаниями типов заданий для отображения в интерфейсе
        self.task_types = {
            "addition": "Сложение двузначных чисел",
            "subtraction": "Вычитание двузначных чисел",
            "multiplication": "Умножение на однозначное",
            "division": "Деление нацело",
            "text_trees": "Текстовая задача (деревья)",
            "difference": "На сколько меньше?",
            "ratio_greater": "Во сколько раз больше?",
            "greater_by": "Число больше на X",
            "less_by": "Число меньше на X",
            "greater_times": "Число больше в X раз",
            "less_times": "Число меньше в X раз",
            "units_conversion": "Перевод единиц измерения"
        }
    
    def generate(self, count_config: Dict[str, int]) -> List[Task]:
        """
        Генерирует задания согласно конфигурации количества для каждого типа.
        
        Аргументы:
            count_config: Словарь вида {тип_задания: количество}
                          Поддерживаемые ключи:
                          'addition', 'subtraction', 'multiplication', 'division',
                          'text_trees', 'difference', 'ratio_greater', 'greater_by',
                          'less_by', 'greater_times', 'less_times', 'units_conversion'
        
        Возвращает:
            Список сгенерированных заданий.
        """
        tasks: List[Task] = []
        task_counter = 1
        
        # Словарь маппинга типа на метод генерации
        generators_map = {
            "addition": self._generate_addition,
            "subtraction": self._generate_subtraction,
            "multiplication": self._generate_multiplication,
            "division": self._generate_division,
            "text_trees": self._generate_text_trees,
            "difference": self._generate_difference,
            "ratio_greater": self._generate_ratio_greater,
            "greater_by": self._generate_greater_by,
            "less_by": self._generate_less_by,
            "greater_times": self._generate_greater_times,
            "less_times": self._generate_less_times,
            "units_conversion": self._generate_units_conversion
        }
        
        # Генерация заданий для каждого типа
        for task_type, count in count_config.items():
            if count <= 0:
                continue
            
            generator_func = generators_map.get(task_type)
            if not generator_func:
                raise ValueError(f"Неизвестный тип задания: {task_type}")
            
            for _ in range(count):
                task = self._generate_with_retry(generator_func)
                task.id = generate_id(task_counter)
                task_counter += 1
                tasks.append(task)
        
        return tasks
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.1 — Сложение двузначных чисел
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_addition(self) -> Task:
        """Генерирует задание на сложение двузначных чисел."""
        a = random.randint(10, 99)
        b = random.randint(10, 99)
        while b == a:  # Обеспечиваем, что числа разные
            b = random.randint(10, 99)
        
        result = a + b
        assert result > 0, "Результат сложения должен быть положительным"
        
        return Task(
            theme=self.theme,
            type=self.task_types["addition"],
            id="",  # Будет установлен позже
            problem_latex=f"${a} + {b} = ?$",
            answer_latex=f"${result}$",
            solution_latex=f"${a} + {b} = {result}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.2 — Вычитание двузначных чисел
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_subtraction(self) -> Task:
        """Генерирует задание на вычитание двузначных чисел."""
        a = random.randint(20, 99)
        b = random.randint(10, a - 5)  # Гарантируем разницу минимум 5
        
        result = a - b
        assert a > b, "Уменьшаемое должно быть больше вычитаемого"
        assert result >= 5, "Результат должен быть не менее 5"
        
        return Task(
            theme=self.theme,
            type=self.task_types["subtraction"],
            id="",
            problem_latex=f"${a} - {b} = ?$",
            answer_latex=f"${result}$",
            solution_latex=f"${a} - {b} = {result}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.3 — Умножение на однозначное
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_multiplication(self) -> Task:
        """Генерирует задание на умножение двузначного на однозначное."""
        a = random.randint(10, 99)
        b = random.randint(2, 9)
        
        result = a * b
        assert result <= 500, "Результат умножения не должен превышать 500"
        
        return Task(
            theme=self.theme,
            type=self.task_types["multiplication"],
            id="",
            problem_latex=f"${a} \\times {b} = ?$",
            answer_latex=f"${result}$",
            solution_latex=f"${a} \\times {b} = {result}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.4 — Деление нацело (ОБРАТНЫЙ МЕТОД)
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_division(self) -> Task:
        """Генерирует задание на деление нацело (обратный метод)."""
        # Шаг 1: Генерируем делитель
        divisor = random.randint(2, 9)
        # Шаг 2: Генерируем результат (частное)
        quotient = random.randint(10, 99)
        # Шаг 3: Вычисляем делимое
        dividend = divisor * quotient
        
        assert dividend % divisor == 0, "Деление должно быть без остатка"
        assert dividend <= 500, "Делимое не должно превышать 500"
        
        return Task(
            theme=self.theme,
            type=self.task_types["division"],
            id="",
            problem_latex=f"${dividend} : {divisor} = ?$",
            answer_latex=f"${quotient}$",
            solution_latex=f"${dividend} : {divisor} = {quotient}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.5 — Текстовая задача (деревья)
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_text_trees(self) -> Task:
        """Генерирует текстовую задачу про деревья/растения."""
        # Варианты объектов для разнообразия
        objects_pairs = [
            ("дубы", "берёзы"),
            ("яблони", "груши"),
            ("розы", "тюльпаны"),
            ("клёны", "липы"),
            ("ель", "сосны")
        ]
        
        obj1, obj2 = random.choice(objects_pairs)
        n = random.randint(2, 15)  # Количество первого типа
        k = random.randint(2, 5)   # Множитель
        
        birches_count = n * k
        total = n + birches_count
        
        assert total <= 100, "Общее количество не должно превышать 100"
        
        # Формируем условие с правильными окончаниями (упрощённо)
        problem_text = f"В сквере растут {obj1} и {obj2}. {obj1.capitalize()} всего {n}, а {obj2} в {k} раза больше. Сколько всего деревьев растёт в сквере?"
        
        # Многошаговое решение с пояснениями
        solution_latex = (
            f"\\begin{{align*}}\n"
            f"\\text{{{obj2.capitalize()}: }} & {n} \\times {k} = {birches_count} \\\\\n"
            f"\\text{{Всего: }} & {n} + {birches_count} = {total}\n"
            f"\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["text_trees"],
            id="",
            problem_latex=f"$\\text{{{problem_text}}}$",
            answer_latex=f"${total}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.6 — На сколько меньше?
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_difference(self) -> Task:
        """Генерирует задание 'На сколько число A меньше числа B?'."""
        diff = random.randint(5, 50)
        a = random.randint(10, 80)
        b = a + diff
        
        assert b <= 99, "Второе число не должно превышать 99"
        
        return Task(
            theme=self.theme,
            type=self.task_types["difference"],
            id="",
            problem_latex=f"На сколько число ${a}$ меньше числа ${b}$?",
            answer_latex=f"${diff}$",
            solution_latex=f"${b} - {a} = {diff}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.7 — Во сколько раз больше? (ОБРАТНЫЙ МЕТОД)
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_ratio_greater(self) -> Task:
        """Генерирует задание 'Во сколько раз A больше B?' (обратный метод)."""
        b = random.randint(5, 30)  # Меньшее число
        k = random.randint(2, 9)   # Кратность
        a = b * k                  # Большее число
        
        assert a % b == 0, "Большее число должно делиться на меньшее без остатка"
        assert a <= 270, "Большее число не должно превышать 270"
        
        return Task(
            theme=self.theme,
            type=self.task_types["ratio_greater"],
            id="",
            problem_latex=f"Во сколько раз ${a}$ больше ${b}$?",
            answer_latex=f"${k}$",
            solution_latex=f"${a} : {b} = {k}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.8 — Число больше на X
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_greater_by(self) -> Task:
        """Генерирует задание 'Какое число больше A на X?'."""
        a = random.randint(20, 80)
        d = random.randint(10, 40)
        result = a + d
        
        assert result <= 150, "Результат не должен превышать 150"
        
        return Task(
            theme=self.theme,
            type=self.task_types["greater_by"],
            id="",
            problem_latex=f"Какое число больше ${a}$ на ${d}$?",
            answer_latex=f"${result}$",
            solution_latex=f"${a} + {d} = {result}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.9 — Число меньше на X
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_less_by(self) -> Task:
        """Генерирует задание 'Какое число меньше A на X?'."""
        d = random.randint(10, 50)
        a = random.randint(d + 10, 90)  # Гарантируем, что результат будет ≥ 10
        result = a - d
        
        assert result >= 5, "Результат должен быть не менее 5"
        
        return Task(
            theme=self.theme,
            type=self.task_types["less_by"],
            id="",
            problem_latex=f"Какое число меньше ${a}$ на ${d}$?",
            answer_latex=f"${result}$",
            solution_latex=f"${a} - {d} = {result}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.10 — Число больше в X раз
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_greater_times(self) -> Task:
        """Генерирует задание 'Какое число больше A в X раз?'."""
        a = random.randint(10, 50)
        k = random.randint(2, 5)
        result = a * k
        
        assert result <= 250, "Результат не должен превышать 250"
        
        return Task(
            theme=self.theme,
            type=self.task_types["greater_times"],
            id="",
            problem_latex=f"Какое число больше ${a}$ в ${k}$ раза?",
            answer_latex=f"${result}$",
            solution_latex=f"${a} \\times {k} = {result}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.11 — Число меньше в X раз (ОБРАТНЫЙ МЕТОД)
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_less_times(self) -> Task:
        """Генерирует задание 'Какое число меньше A в X раз?' (обратный метод)."""
        k = random.randint(2, 5)       # Делитель (кратность)
        quotient = random.randint(10, 40)  # Результат деления
        a = quotient * k               # Исходное число
        
        assert a % k == 0, "Исходное число должно делиться на кратность без остатка"
        assert 20 <= a <= 100, "Исходное число должно быть в диапазоне [20, 100]"
        
        return Task(
            theme=self.theme,
            type=self.task_types["less_times"],
            id="",
            problem_latex=f"Какое число меньше ${a}$ в ${k}$ раза?",
            answer_latex=f"${quotient}$",
            solution_latex=f"${a} : {k} = {quotient}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.12 — Перевод единиц измерения
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_units_conversion(self) -> Task:
        """Генерирует задание на перевод дециметров и сантиметров в сантиметры."""
        dm = random.randint(1, 9)  # Дециметры
        cm = random.randint(0, 9)  # Сантиметры
        
        total_cm = dm * 10 + cm
        
        # Правильное склонение слова "сантиметр" для условия
        cm_word = "см"  # Упрощённо используем сокращение
        
        problem_text = f"Выразите в сантиметрах: ${dm}$ дм ${cm}$ {cm_word}."
        solution_latex = f"${dm} \\times 10 + {cm} = {total_cm}$"
        
        return Task(
            theme=self.theme,
            type=self.task_types["units_conversion"],
            id="",
            problem_latex=problem_text,
            answer_latex=f"${total_cm}$",
            solution_latex=solution_latex
        )


def generate_tasks(count_config: Dict[str, int]) -> List[Dict[str, Any]]:
    """
    Основная функция генерации заданий.
    
    Аргументы:
        count_config: Словарь с количеством заданий для каждого типа
        
    Возвращает:
        Список заданий в формате словарей для сериализации в JSON.
    """
    generator = MentalArithmeticGenerator()
    tasks = generator.generate(count_config)
    return [task.to_dict() for task in tasks]


def export_to_json(tasks: List[Dict[str, Any]], filename: str = None) -> str:
    """
    Экспортирует задания в JSON-строку.
    
    Аргументы:
        tasks: Список заданий в формате словарей
        filename: Имя файла (опционально, для генерации имени файла)
    
    Возвращает:
        JSON-строка с заданиями.
    """
    metadata = {
        "generation_date": datetime.now().isoformat(),
        "total_tasks": len(tasks),
        "theme": "Устный счёт"
    }
    
    export_data = {
        "metadata": metadata,
        "tasks": tasks
    }
    
    return json.dumps(export_data, ensure_ascii=False, indent=2, default=str)