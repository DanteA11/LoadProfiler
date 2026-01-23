__all__ = ["Comparator"]

import datetime
import warnings
from typing import Union, Iterable, TypeVar
from functools import singledispatchmethod

import pandas as pd

from .plot import generate_line_series

Self = TypeVar("Self", bound="Comparator")

class Comparator:
    def __init__(
        self,
        data: pd.DataFrame,
        profile: pd.DataFrame,
        grouped: pd.DataFrame,
        all_operations: pd.DataFrame,
        accurancy: float,
        critical_operations: Iterable[str],
        heavy_operations: Iterable[str],
        min_count: int
        ):
        """
        Класс для сравнения текущего профиля нагрузки с выбранным днем.

        Сравнение проводится путем вызова метода compare. Также можно отдельно вызвать методы prepare и show.
        После вызова метода prepare или compare в свойстве new_profile будет доступен профиль за день, выбранный для сравнения.

        Итоговые графики отображают операции за усреднённый день, из которого был получен профиль,
        и операции по дню, который был выбран. Выбранный день также фильтруется по возможному профилю,
        который рассчитывается как основной, с переданной точностью, критическими и тяжёлыми операциями
        и минимальным количеством для попадания в профиль.

        Возможна ситуация, при которой на некоторых графиках будет отображаться только одна линия (из профиля или из дня для сравнения).
        Это связано с тем, что операция отсутствует в одном из профилей (новом или старом) и присутствует в другом.

        Для отключения такого поведения и отображения всех операций на графиках,
        можно вызвать метод disable_profile_filter(). Чтобы вернуть такое поведение обратно,
        нужно вызвать enable_profile_filter().

        Если нужно сравнить операции за переданную ранее дату с новой датой, можно создать новый экземпляр Comparator,
        вызвав метод create_date_comparator().

        :param data: Исходные данные для анализа.
        :param profile: Текущий профиль нагрузки.
        :param grouped: Усреднённые операции, на основании которых вычислялся профиль.
        :param all_operations: Список операций, на основании которых вычислялся профиль.
        :param accurancy: Точность профиля.
        :param critical_operations: Список критичных операций.
        :param heavy_operations: Список тяжёлых операций.
        :param min_count: Минимальное количество операций в час для попадания в профиль.
        """
        self.__profile = profile
        
        self.__all_operations = all_operations.copy()
        self.__data = data.copy()
        self.__grouped = grouped.copy()
        self.__accurancy = accurancy
        self.__critical_operations = tuple(critical_operations)
        self.__heavy_operations = tuple(heavy_operations)
        self.__min_count = min_count
        
        self.__use_profile_filter = True
        self.__profile_data = self._prepare_profile_data()
        self.__new_profile_data = None
        self.__new_profile = None
        self.__new_all_operations = None
        self.__comparison_data = None
        self.__compared_date = None
        self.__change_state = False
        self._profile_name = "profile"

    def disable_profile_filter(self):
        """
        Отключает фильтрацию по профилю.
        
        На графике будут отображаться все сценарии.
        """
        if not self.__use_profile_filter:
            return
        self.__use_profile_filter = False
        self._after_change()

    def enable_profile_filter(self):
        """
        Включает фильтрацию по профилю.
        
        На графике будут отображаться сценарии из профиля.
        """
        if self.__use_profile_filter:
            return
        self._use_profile_filter = True
        self._after_change()
    
    def prepare(self, compared_date: Union[str, datetime.date, datetime.datetime]):
        if self.__change_state:
            self.__change_state = False
            return
        compared_date = self._prepare_date(compared_date)
        if self.__compared_date == compared_date:
            self._prepare()
            return
        self.__compared_date = compared_date
        self.__new_profile_data = self.get_data_by_date(compared_date, check_date=False)
        self.__new_profile = self._prepare_new_profile(self.__new_profile_data)
        self._prepare()
    
    def show(self, *, save: bool = False, save_path: str = "comparison.png"):
        if self.__comparison_data is None:
            warnings.warn("Перед выводом графика необходимо выполнить prepare для подготовки данных.")
            return
        generate_line_series(self.__comparison_data, save=save, save_path=save_path)
    
    def compare(
        self, 
        compared_date: Union[str, datetime.date, datetime.datetime], 
        save: bool = False, 
        save_path: str = "comparison.png"
        ):
        self.prepare(compared_date)
        self.show(save=save, save_path=save_path)
    
    def get_data_by_date(self, date: Union[str, datetime.date, datetime.datetime], *, check_date: bool = True):
        if check_date:
            date = self._prepare_date(date)
        new_data = self.__data.loc[(self.__data["date"] == date)].reset_index(drop=True)[["name", "count", "hour"]].copy()
        if new_data.empty:
            raise ValueError(f"Нет данных за указанную дату {date}")
        return new_data

    def create_date_comparator(self) -> Self:
        if self.__compared_date is None:
            raise ValueError("Необходимо вызвать метод prepare перед созданием нового сравнителя.")
        instance = self.__class__(
            data=self.__data,
            profile=self.new_profile,
            grouped=self.__new_profile_data,
            all_operations=self.new_all_operations,
            accurancy=self.__accurancy,
            critical_operations=self.__critical_operations,
            heavy_operations=self.__heavy_operations,
            min_count=self.__min_count
        )
        instance._profile_name = self.__compared_date
        return instance

    @property
    def all_operations(self):
        """Таблица для получения информации о точности профиля."""
        return self.__all_operations.copy()
    
    @property
    def new_all_operations(self):
        """Таблица для получения информации о точности нового профиля."""
        if self.__new_all_operations is None:
            return pd.DataFrame(
                data={"name": [], "count": [], "accurancy": []}
            )
        return self.__new_all_operations.copy()
    
    @property
    def profile_filter_status(self) -> bool:
        """Включена ли фильтрация по именам из профиля."""
        return self.__profile_filter
    
    @property
    def profile(self):
        return self.__profile.copy()
    
    @property
    def new_profile(self):
        if self.__new_profile is None:
            return pd.DataFrame(
                data={"name": [], "count": [], "percent": []}
            )
        return self.__new_profile.copy()
    
    @singledispatchmethod
    @classmethod
    def _prepare_date(cls, compared_date):
        raise TypeError(f"Тип: {type(compared_date).__name__} не поддерживается.")
    
    @_prepare_date.register(str)
    @classmethod
    def _(cls, compared_date):
        datetime.datetime.strptime(compared_date, "%Y-%m-%d")
        return compared_date
    
    @_prepare_date.register(datetime.date)
    @classmethod
    def _(cls, compared_date):
        return compared_date.isoformat()

    @_prepare_date.register(datetime.datetime)
    @classmethod
    def _(cls, compared_date):
        return compared_date.strftime("%Y-%m-%d")

    def _after_change(self):
        if self.__compared_date is None:
            return
        self.__change_state = True
        self._prepare()

    def _prepare(self):
        new_profile_data = self.__new_profile_data.copy()
        profile_data = self.__profile_data.copy()
        if self.__use_profile_filter:  # если True, фильтруем по именам из профиля
            profile_data = profile_data.loc[profile_data.name.isin(self.__profile.name)]
            new_profile_data = new_profile_data.loc[new_profile_data.name.isin(self.__new_profile.name)]
        new_profile_data["agg_class"] = self.__compared_date if self.__compared_date else "compared"
        profile_data["agg_class"] = self._profile_name
        # Склеиваем и удаляем индекс
        new_profile_data = new_profile_data.set_index("name")
        profile_data = profile_data.set_index("name")
        self.__comparison_data = pd.concat([profile_data, new_profile_data]).reset_index()
    
    def _prepare_new_profile(self, data: pd.DataFrame) -> pd.DataFrame:
        max_hours = data.loc[data.groupby("name")["count"].idxmax()].reset_index(drop=True)
        max_hours_all = data.groupby("hour", as_index=False).sum()
        maximum = max_hours_all["count"].max()
        maximum_hour = max_hours_all[max_hours_all["count"] == maximum]["hour"].min()
        hours = max_hours_all.loc[
            (max_hours_all["count"] > maximum * 0.9) &
            ((max_hours_all["hour"] == maximum_hour) |
             (max_hours_all["hour"] == maximum_hour - 1) |
             (max_hours_all["hour"] == maximum_hour + 1))
        ]["hour"].unique()
    
        result_grouped = data.loc[data["hour"].isin(hours)].reset_index(drop=True)
        all_operations = result_grouped.sort_values(by="count", ascending=False).reset_index(drop=True)
        result_grouped = result_grouped.groupby("name", as_index=False)["count"].max()
        all_operations["accurancy"] = (all_operations["count"].cumsum() / all_operations["count"].sum()) * 100
        self.__new_all_operations = all_operations
        all_operations["accurancy"] = all_operations["accurancy"].round(2)
    
        profile = all_operations.loc[
            (all_operations["accurancy"].round() <= self.__accurancy) |
            (all_operations["name"].isin(self.__critical_operations)) |
            (all_operations["name"].isin(self.__heavy_operations))
        ]
        profile = profile[["name", "count"]].reset_index(drop=True)
        profile["percent"] = (profile["count"] / profile["count"].sum()) * 100
        profile = profile[profile["count"] >= self.__min_count]
        profile["percent"] = profile["percent"].round(2)
        return profile
    
    def _prepare_profile_data(self) -> pd.DataFrame:
        # Подготавливаем данные профиля к склеиванию
        result = self.__grouped.copy().groupby(
            ["name", "hour"], as_index=False
        )["count"].max().sort_values(by="count", ascending=False).reset_index(drop=True)
        result["count"] = result["count"].astype("float64")
        return result
