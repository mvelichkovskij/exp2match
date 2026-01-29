"""
Streamlit-интерфейс для генератора математических заданий.
Предоставляет удобный веб-интерфейс с настройками и экспортм в JSON.
"""

import streamlit as st
from datetime import datetime
import json
from generators import generate_tasks, export_to_json


def main():
    # Настройка страницы
    st.set_page_config(
        page_title="Генератор математических заданий",
        page_icon="🧮",
        layout="wide"
    )
    
    # Заголовок приложения
    st.title("🧮 Генератор математических заданий: Устный счёт")
    st.markdown("Создавайте задания для отработки навыков устного счёта с автоматической валидацией и экспортом в JSON.")
    
    # Инициализация состояния сессии
    if 'generated_tasks' not in st.session_state:
        st.session_state.generated_tasks = []
    
    # ════════════════════════════════════════════════════════════════════════════
    # БОКОВАЯ ПАНЕЛЬ С НАСТРОЙКАМИ
    # ════════════════════════════════════════════════════════════════════════════
    
    with st.sidebar:
        st.header("⚙️ Настройки генератора")
        st.markdown("---")
        
        # Словарь для хранения количества заданий каждого типа
        count_config = {}
        
        # ТИП 1.1 — Сложение двузначных чисел
        st.subheader("Тип 1.1: Сложение")
        count_config["addition"] = st.slider(
            "Количество заданий",
            min_value=0,
            max_value=15,
            value=0,
            key="addition_slider"
        )
        
        # ТИП 1.2 — Вычитание двузначных чисел
        st.subheader("Тип 1.2: Вычитание")
        count_config["subtraction"] = st.slider(
            "Количество заданий",
            min_value=0,
            max_value=15,
            value=0,
            key="subtraction_slider"
        )
        
        # ТИП 1.3 — Умножение на однозначное
        st.subheader("Тип 1.3: Умножение")
        count_config["multiplication"] = st.slider(
            "Количество заданий",
            min_value=0,
            max_value=15,
            value=0,
            key="multiplication_slider"
        )
        
        # ТИП 1.4 — Деление нацело
        st.subheader("Тип 1.4: Деление нацело")
        count_config["division"] = st.slider(
            "Количество заданий",
            min_value=0,
            max_value=15,
            value=0,
            key="division_slider"
        )
        
        # ТИП 1.5 — Текстовая задача (деревья)
        st.subheader("Тип 1.5: Текстовые задачи")
        count_config["text_trees"] = st.slider(
            "Количество заданий",
            min_value=0,
            max_value=15,
            value=0,
            key="text_trees_slider"
        )
        
        # ТИП 1.6 — На сколько меньше?
        st.subheader("Тип 1.6: Разница чисел")
        count_config["difference"] = st.slider(
            "Количество заданий",
            min_value=0,
            max_value=15,
            value=0,
            key="difference_slider"
        )
        
        # ТИП 1.7 — Во сколько раз больше?
        st.subheader("Тип 1.7: Кратность")
        count_config["ratio_greater"] = st.slider(
            "Количество заданий",
            min_value=0,
            max_value=15,
            value=0,
            key="ratio_greater_slider"
        )
        
        # ТИП 1.8 — Число больше на X
        st.subheader("Тип 1.8: Больше на X")
        count_config["greater_by"] = st.slider(
            "Количество заданий",
            min_value=0,
            max_value=15,
            value=0,
            key="greater_by_slider"
        )
        
        # ТИП 1.9 — Число меньше на X
        st.subheader("Тип 1.9: Меньше на X")
        count_config["less_by"] = st.slider(
            "Количество заданий",
            min_value=0,
            max_value=15,
            value=0,
            key="less_by_slider"
        )
        
        # ТИП 1.10 — Число больше в X раз
        st.subheader("Тип 1.10: Больше в X раз")
        count_config["greater_times"] = st.slider(
            "Количество заданий",
            min_value=0,
            max_value=15,
            value=0,
            key="greater_times_slider"
        )
        
        # ТИП 1.11 — Число меньше в X раз
        st.subheader("Тип 1.11: Меньше в X раз")
        count_config["less_times"] = st.slider(
            "Количество заданий",
            min_value=0,
            max_value=15,
            value=0,
            key="less_times_slider"
        )
        
        # ТИП 1.12 — Перевод единиц измерения
        st.subheader("Тип 1.12: Единицы измерения")
        count_config["units_conversion"] = st.slider(
            "Количество заданий",
            min_value=0,
            max_value=15,
            value=0,
            key="units_conversion_slider"
        )
        
        # Подсчёт общего количества заданий
        total_tasks = sum(count_config.values())
        st.markdown("---")
        st.subheader(f"Всего заданий: {total_tasks}")
        
        # Кнопка генерации
        st.markdown("---")
        generate_button = st.button("🚀 Сгенерировать задания", type="primary", use_container_width=True)
        
        # Информация о приложении
        st.markdown("---")
        st.caption("Версия: 1.0.0")
        st.caption("© 2026 Генератор математических заданий")
    
    # ════════════════════════════════════════════════════════════════════════════
    # ГЕНЕРАЦИЯ ЗАДАНИЙ ПО КЛИКУ КНОПКИ
    # ════════════════════════════════════════════════════════════════════════════
    
    if generate_button:
        if total_tasks == 0:
            st.warning("⚠️ Укажите количество заданий хотя бы для одного типа.")
        else:
            try:
                with st.spinner("Генерация заданий..."):
                    # Генерация заданий
                    tasks = generate_tasks(count_config)
                    st.session_state.generated_tasks = tasks
                
                st.success(f"✅ Успешно сгенерировано {total_tasks} заданий!")
                
                # Автоматический переход на вкладку "Предпросмотр"
                st.session_state.active_tab = "preview"
                
            except Exception as e:
                st.error(f"❌ Ошибка при генерации заданий: {str(e)}")
    
    # ════════════════════════════════════════════════════════════════════════════
    # ОСНОВНАЯ ОБЛАСТЬ: ВКЛАДКИ
    # ════════════════════════════════════════════════════════════════════════════
    
    if not st.session_state.generated_tasks:
        st.info("ℹ️ Настройте параметры в боковой панели и нажмите «Сгенерировать задания».")
        return
    
    # Создание вкладок
    tab_preview, tab_export = st.tabs(["📋 Предпросмотр", "💾 Экспорт"])
    
    # ════════════════════════════════════════════════════════════════════════════
    # ВКЛАДКА 1: ПРЕДПРОСМОТР
    # ════════════════════════════════════════════════════════════════════════════
    
    with tab_preview:
        st.subheader("Сгенерированные задания")
        
        # Подготовка данных для таблицы
        table_data = []
        for task in st.session_state.generated_tasks:
            table_data.append({
                "ID": task["id"],
                "Тип": task["type"],
                "Условие": task["problem_latex"],
                "Ответ": task["answer_latex"]
            })
        
        # Отображение таблицы
        st.dataframe(
            table_data,
            use_container_width=True,
            height=400,
            column_config={
                "ID": st.column_config.TextColumn("ID", width="small"),
                "Тип": st.column_config.TextColumn("Тип задания", width="medium"),
                "Условие": st.column_config.TextColumn("Условие", width="large"),
                "Ответ": st.column_config.TextColumn("Ответ", width="small")
            }
        )
        
        # Статистика
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Всего заданий", len(st.session_state.generated_tasks))
        with col2:
            unique_types = len(set(t["type"] for t in st.session_state.generated_tasks))
            st.metric("Уникальных типов", unique_types)
        with col3:
            st.metric("Дата генерации", datetime.now().strftime("%d.%m.%Y %H:%M"))
    
    # ════════════════════════════════════════════════════════════════════════════
    # ВКЛАДКА 2: ЭКСПОРТ
    # ════════════════════════════════════════════════════════════════════════════
    
    with tab_export:
        st.subheader("Экспорт в JSON")
        
        # Генерация JSON
        json_str = export_to_json(st.session_state.generated_tasks)
        
        # Превью JSON (первые 1000 символов)
        st.text_area(
            "Превью JSON-файла",
            value=json_str[:1000] + "..." if len(json_str) > 1000 else json_str,
            height=300,
            disabled=True
        )
        
        # Кнопка скачивания
        st.markdown("---")
        timestamp = datetime.now().strftime("%d%m%Y_%H%M%S")
        filename = f"math_tasks_{timestamp}.json"
        
        st.download_button(
            label="📥 Скачать JSON-файл",
            data=json_str,
            file_name=filename,
            mime="application/json",
            type="primary",
            use_container_width=True
        )
        
        # Инструкция
        st.markdown("### ℹ️ Инструкция по использованию")
        st.markdown("""
        1. Скачайте JSON-файл с помощью кнопки выше
        2. Файл содержит:
           - Метаданные (дата генерации, общее количество заданий)
           - Все задания со структурированными полями
        3. Формат совместим с системами импорта образовательных платформ
        4. Кодировка: UTF-8 (поддержка кириллицы)
        """)


if __name__ == "__main__":
    main()