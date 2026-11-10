import sys
from typing import Dict, List, Optional, Tuple
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

GENRES = ["Фантастика", "Драма", "Комедия", "Триллер", "Ужасы", "Анимация", "Боевик"]


class MovieCatalogNoDb(QMainWindow):
    """Каталог фильмов на PyQt6 без базы данных (хранение в памяти)."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Каталог фильмов (без БД) — PyQt6")
        self.resize(680, 620)

        self.movies: List[Dict[str, object]] = []
        # Хранит индексы из self.movies для каждой строки в QListWidget
        self.visible_indices: List[int] = []

        self._init_ui()
        self._connect_events()
        self.refresh_list()

    def _init_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(10)

        title_label = QLabel("Каталог фильмов")
        title_font = QFont()
        title_font.setPointSize(15)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)

        # Блок добавления фильма
        add_group = QGroupBox("Добавить запись")
        grid = QGridLayout()
        grid.setSpacing(8)

        grid.addWidget(QLabel("Название:"), 0, 0)
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Например: Интерстеллар")
        grid.addWidget(self.title_input, 0, 1)

        grid.addWidget(QLabel("Год выхода:"), 1, 0)
        self.year_input = QLineEdit()
        self.year_input.setPlaceholderText("Целое число (1888–2026)")
        grid.addWidget(self.year_input, 1, 1)

        grid.addWidget(QLabel("Жанр:"), 2, 0)
        self.genre_combo = QComboBox()
        self.genre_combo.addItems(GENRES)
        grid.addWidget(self.genre_combo, 2, 1)

        add_group.setLayout(grid)
        main_layout.addWidget(add_group)

        # Формат и статус просмотра
        options_row = QHBoxLayout()

        type_group = QGroupBox("Формат")
        type_layout = QHBoxLayout()
        self.rb_movie = QRadioButton("Фильм")
        self.rb_series = QRadioButton("Сериал")
        self.rb_movie.setChecked(True)
        type_layout.addWidget(self.rb_movie)
        type_layout.addWidget(self.rb_series)
        type_group.setLayout(type_layout)

        status_group = QGroupBox("Статус")
        status_layout = QHBoxLayout()
        self.cb_watched = QCheckBox("Уже просмотрено")
        status_layout.addWidget(self.cb_watched)
        status_group.setLayout(status_layout)

        options_row.addWidget(type_group)
        options_row.addWidget(status_group)
        main_layout.addLayout(options_row)

        # Кнопки работы с формой
        form_buttons = QHBoxLayout()
        self.btn_add = QPushButton("Добавить в каталог")
        self.btn_clear_form = QPushButton("Очистить поля")
        form_buttons.addWidget(self.btn_add)
        form_buttons.addWidget(self.btn_clear_form)
        form_buttons.addStretch()
        main_layout.addLayout(form_buttons)

        # Поиск и фильтрация
        filter_group = QGroupBox("Поиск и фильтрация")
        filter_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по названию...")
        filter_layout.addWidget(self.search_input)

        filter_layout.addWidget(QLabel("Жанр:"))
        self.filter_genre_combo = QComboBox()
        self.filter_genre_combo.addItems(["Все жанры", *GENRES])
        filter_layout.addWidget(self.filter_genre_combo)

        filter_layout.addWidget(QLabel("Статус:"))
        self.filter_status_combo = QComboBox()
        self.filter_status_combo.addItems(["Все", "Просмотрено", "Не просмотрено"])
        filter_layout.addWidget(self.filter_status_combo)

        filter_group.setLayout(filter_layout)
        main_layout.addWidget(filter_group)

        # Статистика и список
        self.stats_label = QLabel()
        main_layout.addWidget(self.stats_label)

        self.movie_list = QListWidget()
        main_layout.addWidget(self.movie_list)

        # Действия над выбранной записью и каталогом
        action_buttons = QHBoxLayout()
        self.btn_toggle_watched = QPushButton("Переключить статус")
        self.btn_delete = QPushButton("Удалить выбранный")
        self.btn_clear_all = QPushButton("Очистить каталог")
        self.btn_about = QPushButton("О программе")

        action_buttons.addWidget(self.btn_toggle_watched)
        action_buttons.addWidget(self.btn_delete)
        action_buttons.addWidget(self.btn_clear_all)
        action_buttons.addStretch()
        action_buttons.addWidget(self.btn_about)
        main_layout.addLayout(action_buttons)

    def _connect_events(self) -> None:
        self.btn_add.clicked.connect(self.add_movie)
        self.btn_clear_form.clicked.connect(self.clear_form)
        self.btn_toggle_watched.clicked.connect(self.toggle_watched)
        self.btn_delete.clicked.connect(self.delete_selected)
        self.btn_clear_all.clicked.connect(self.clear_catalog)
        self.btn_about.clicked.connect(self.show_about)

        self.title_input.returnPressed.connect(self.year_input.setFocus)
        self.year_input.returnPressed.connect(self.add_movie)

        self.search_input.textChanged.connect(self.refresh_list)
        self.filter_genre_combo.currentIndexChanged.connect(self.refresh_list)
        self.filter_status_combo.currentIndexChanged.connect(self.refresh_list)

    def _validate_form(self) -> Tuple[bool, str, str, int]:
        title = self.title_input.text().strip()
        year_raw = self.year_input.text().strip()

        if not title:
            return False, "Введите название фильма или сериала.", "", 0
        if not year_raw:
            return False, "Введите год выхода.", "", 0

        try:
            year = int(year_raw)
        except ValueError:
            return False, "Год выхода должен быть целым числом.", "", 0

        if not (1888 <= year <= 2026):
            return False, "Год выхода должен быть в диапазоне от 1888 до 2026.", "", 0

        return True, "", title, year

    def add_movie(self) -> None:
        ok, err, title, year = self._validate_form()
        if not ok:
            QMessageBox.warning(self, "Ошибка ввода", err)
            return

        media_type = "Сериал" if self.rb_series.isChecked() else "Фильм"
        self.movies.append({
            "title": title,
            "year": year,
            "genre": self.genre_combo.currentText(),
            "media_type": media_type,
            "watched": self.cb_watched.isChecked(),
        })
        self.clear_form()
        self.refresh_list()

    def clear_form(self) -> None:
        self.title_input.clear()
        self.year_input.clear()
        self.genre_combo.setCurrentIndex(0)
        self.rb_movie.setChecked(True)
        self.cb_watched.setChecked(False)
        self.title_input.setFocus()

    def _get_selected_movie_index(self) -> Optional[int]:
        row = self.movie_list.currentRow()
        if row < 0 or row >= len(self.visible_indices):
            return None
        return self.visible_indices[row]

    def toggle_watched(self) -> None:
        movie_idx = self._get_selected_movie_index()
        if movie_idx is None:
            QMessageBox.warning(self, "Выбор записи", "Выберите фильм или сериал в списке.")
            return

        self.movies[movie_idx]["watched"] = not bool(self.movies[movie_idx]["watched"])
        self.refresh_list(select_movie_idx=movie_idx)

    def delete_selected(self) -> None:
        movie_idx = self._get_selected_movie_index()
        if movie_idx is None:
            QMessageBox.warning(self, "Выбор записи", "Выберите запись для удаления.")
            return

        removed = self.movies.pop(movie_idx)
        self.refresh_list()
        QMessageBox.information(self, "Удалено", f"Запись «{removed['title']}» удалена.")

    def clear_catalog(self) -> None:
        if not self.movies:
            QMessageBox.information(self, "Каталог", "Каталог уже пуст.")
            return

        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Удалить все записи из текущего каталога?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.movies.clear()
            self.refresh_list()

    def refresh_list(self, select_movie_idx: Optional[int] = None) -> None:
        query = self.search_input.text().strip().lower()
        genre_filter = self.filter_genre_combo.currentText()
        status_filter = self.filter_status_combo.currentText()

        total_count = len(self.movies)
        watched_count = sum(1 for m in self.movies if bool(m["watched"]))

        self.movie_list.clear()
        self.visible_indices.clear()

        for idx, movie in enumerate(self.movies):
            title = str(movie["title"])
            year = int(movie["year"])
            genre = str(movie["genre"])
            media_type = str(movie["media_type"])
            watched = bool(movie["watched"])

            if query and query not in title.lower():
                continue
            if genre_filter != "Все жанры" and genre != genre_filter:
                continue
            if status_filter == "Просмотрено" and not watched:
                continue
            if status_filter == "Не просмотрено" and watched:
                continue

            status_label = "Просмотрено" if watched else "Не просмотрено"
            self.movie_list.addItem(
                f"{title} ({year}) — {media_type} | {genre} | {status_label}"
            )
            self.visible_indices.append(idx)

        self.stats_label.setText(
            f"Всего в каталоге: {total_count} | Просмотрено: {watched_count} | "
            f"Показано в списке: {len(self.visible_indices)}"
        )

        if select_movie_idx is not None and select_movie_idx in self.visible_indices:
            row_to_select = self.visible_indices.index(select_movie_idx)
            self.movie_list.setCurrentRow(row_to_select)

    def show_about(self) -> None:
        QMessageBox.information(
            self,
            "О программе",
            "Каталог фильмов на PyQt6 (версия без базы данных).\n"
            "Данные хранятся в памяти во время сеанса работы.",
        )


def main() -> None:
    app = QApplication(sys.argv)
    window = MovieCatalogNoDb()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()