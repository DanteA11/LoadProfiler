__all__ = ["generate_box_plot", "generate_line_plot", "generate_gist_series", "generate_line_series", "generate_pie_plot"]

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

def generate_box_plot(data: pd.DataFrame, *, x: str = "day_name", xlabel: str = "Дни недели") -> None:
    """Функция для построения boxplot."""
    sns.boxplot(
        data=data,
        x=x,
        y="count",
        hue=x,
        legend=False,
        width=0.5,
        showmeans=True,
        meanprops={
            "marker": "o",
            "markerfacecolor": "white",
            "markeredgecolor": "black",
            "markersize": 8
        },
        palette="bright",       # палитра для каждого уровня x
        flierprops={
            "marker": "D",
            "markerfacecolor": "black",
            "markeredgecolor": "black",
            "markersize": 4
        }
    )
    plt.xlabel(xlabel)
    plt.ylabel("Количество")
    plt.show()

def generate_line_plot(df: pd.DataFrame, *, hue: str = "date", ncol: int = 15) -> None:
    """Функция для построения линейного графика."""
    sns.lineplot(data=df, x="hour", y="count", hue=hue)
    plt.xlabel("Часы")
    plt.ylabel("Количество")
    plt.xticks(range(24)) # Добавляем деления для оси x
    plt.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.1),
        ncol=ncol # Количество столбцов в легенде
    )
    plt.tight_layout() # Автоотступы в легенде
    plt.show()

def generate_gist_series(data: pd.DataFrame, *, col: str = "name") -> None:
    """
    Строит гистограмму для каждого уникального col.

    :param data: Данные для построения графиков.
    :param col: Имя колонки для определения количества графиков и их названия.
    """
    g = sns.FacetGrid(data=data, col=col, col_wrap=3, height=4, aspect=1.5, sharey=False, sharex=False)
    g.map(sns.barplot, "hour", "count", order=range(24))
    g.set_axis_labels("Часы", "Количество")
    g.set_titles("{col_name}")
    plt.tight_layout()
    plt.show()

def generate_line_series(data: pd.DataFrame, *, save: bool = False, save_path: str = "comparison.png"):
    g = sns.FacetGrid(data=data, col="name", hue="agg_class",
                      col_wrap=3, height=4, aspect=1.5, sharey=False, sharex=False, legend_out=False)
    g.map(sns.lineplot, "hour", "count")
    g.set_axis_labels("Часы", "Количество")
    g.set(xticks=range(24))
    for ax in g.axes.flat:
        ax.legend(title="Тип данных", loc="upper left")
    g.set_titles("{col_name}")
    g.tight_layout()
    if save:
        plt.savefig(save_path)
    plt.show()

def generate_pie_plot(data: pd.DataFrame, col: str = "count", labels: str = "name"):
    plt.pie(data[col], radius=1.0, textprops={"fontsize": 13})
    plt.legend(
        labels=data[labels],
        loc="lower center",
        bbox_to_anchor=(0.5, -0.15),
        ncol=4  # Количество столбцов в легенде
    )
    plt.show()
    