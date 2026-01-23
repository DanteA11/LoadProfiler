__all__ = ["data_filter_by_box", "data_filter_by_line"]
from typing import Iterable

import pandas as pd


def data_filter_by_box(data: pd.DataFrame, *, value_from: int = None, value_to: int = None, weekday_numbers: Iterable[int] = ()):
    """
    Функция фильтрует значения датасета для графика boxplot.

    :param data: Данные для фильтрации. Будет создаваться копия.
    :param value_from: Нижний порог количества операций для вхождения.
    :param value_to: Верхний порог количества операций для вхождения.
    :param weekday_number: Номера дней недели, которые войдут в выборку. Нумерация с нуля (Понедельник).
    """
    data = data.copy()
    check = (~data["day_order"].isin(weekday_numbers))
    if value_from:
        check = check & (data["count"] >= value_from)
    if value_to:
        check = check & (data["count"] <= value_to)
    return data.loc[check]

def data_filter_by_line(
    df: pd.DataFrame, 
    hour: int, 
    count_from: int, 
    count_to: int, 
    *,
    dates_by_filter: Iterable[str] = (), 
    reverse: bool = False
) -> pd.DataFrame:
    """
    Фунция для фильтрации данных.

    :param df: Исходный датафрейм.
    :param hour: Час, по которому фильтруем.
    :param count_from: Миниум диапазона количества.
    :param count_to: Максимум диапазона количества.
    :param dates_by_filter: Список дат для отфильтровывания.
      Указанные даты будут убраны из итогового датафрейма.
    :param reverse: Обращает фильтр по датам, оставляя только указааные даты.

    :return: Датафрейм с отфильтрованными значениями.
    """
    data_by_filter = df.loc[df["date"].isin(dates_by_filter)] if reverse else df.loc[~df["date"].isin(dates_by_filter)]
    data_by_filter = data_by_filter.loc[
        (data_by_filter["hour"] == hour) & (data_by_filter["count"] >= count_from) & (data_by_filter["count"] <= count_to)
    ]
    dates_in_filtered = data_by_filter["date"].unique() # Достаем уникальные значения даты.
    filtered_data = df[df["date"].isin(dates_in_filtered)] # Отфильтровываем необходимые данные.
    return filtered_data
    