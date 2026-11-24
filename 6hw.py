"""Домашняя работа №6: каталог фильмов с SQLite и внешней SQL-схемой."""

import sqlite3
import sys
from pathlib import Path
from typing import List, Optional, Tuple

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


SQLITE_FILE = Path(__file__).resolve().with_name("movies.sqlite3")
SCHEMA_FILE = Path(__file__).resolve().with_name("schema.sql")
GENRES = ["Фантастика", "Драма", "Комедия", "Триллер", "Ужасы", "Анимация", "Боевик"]


class MovieDatabase:
    def __init__(self, db_path: Path, schema_path: Path) -> None:
        self.schema_path = schema_path
        self.connection = sqlite3.connect(db_path, timeout=5)
        self.connection.execute("PRAGMA foreign_keys = ON")

    def create_tables(self) -> None:
        sql_script = self.schema_path.read_text(encoding="utf-8")
        cursor = self.connection.cursor()
        try:
            cursor.executescript(sql_script)
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise
        finally:
            cursor.close()

    def add_movie(
        self,
        title: str,
        release_year: int,
        genre: str,
        media_type: str,
        watched: bool,
    ) -> None:
        cursor = self.connection.cursor()
        try:
            cursor.execute("SELECT id FROM genres WHERE name = ?", (genre,))
            found = cursor.fetchone()

            if found is None:
                cursor.execute("INSERT INTO genres (name) VALUES (?)", (genre,))
                cursor.execute("SELECT id FROM genres WHERE name = ?", (genre,))
                genre_id = cursor.fetchone()[0]
            else:
                genre_id = found[0]

            cursor.execute(
                """
                INSERT INTO movies (genre_id, title, release_year, media_type, watched)
                VALUES (?, ?, ?, ?, ?)
                """,
                (genre_id, title, release_year, media_type, int(watched)),
            )
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise
        finally:
            cursor.close()

    def toggle_watched(self, movie_id: int, current_watched: bool) -> None:
        new_value = 0 if current_watched else 1
        cursor = self.connection.cursor()
        try:
            cursor.execute(
                "UPDATE movies SET watched = ? WHERE id = ?",
                (new_value, movie_id),
            )
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise
        finally:
            cursor.close()

    def delete_movie(self, movie_id: int) -> None:
        cursor = self.connection.cursor()
        try:
            cursor.execute("DELETE FROM movies WHERE id = ?", (movie_id,))
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise
        finally:
            cursor.close()

    def read_data(self) -> Tuple[List[str], List[Tuple]]:
        cursor = self.connection.cursor()
        try:
            cursor.execute("SELECT name FROM genres ORDER BY id")
            genres = [row[0] for row in cursor.fetchall()]

            cursor.execute("""
                SELECT movies.id, movies.title, movies.release_year,
                       genres.name, movies.media_type, movies.watched
                FROM movies
                JOIN genres ON genres.id = movies.genre_id
                ORDER BY movies.id DESC
            """)
            movies = cursor.fetchall()
            self.connection.commit()
            return genres, movies
        except Exception:
            self.connection.rollback()
            raise
        finally:
            cursor.close()

    def close(self) -> None:
        self.connection.close()


class MovieCatalog(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.database: Optional[MovieDatabase] = None
        self.all_movies: List[Tuple] = []
        self.visible_movies: List[Tuple] = []
        self.setWindowTitle("Cinema Vault — ДЗ №6")
        self.resize(900, 680)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.setCentralWidget(scroll)
        panel = QWidget()
        scroll.setWidget(panel)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(10)

        top_row = QHBoxLayout()
        top_row.setSpacing(10)

        header_card = QFrame()
        header_card.setObjectName("card")
        header_layout = QVBoxLayout(header_card)
        header_layout.setContentsMargins(14, 10, 14, 10)
        header_layout.setSpacing(4)

        title = QLabel("CINEMA VAULT")
        title.setObjectName("title")
        self.db_label = QLabel(f"SQLite · {SQLITE_FILE.name}")
        self.db_label.setObjectName("muted")
        header_layout.addWidget(title)
        header_layout.addWidget(self.db_label)

        refresh_row = QHBoxLayout()
        refresh_row.setContentsMargins(0, 2, 0, 0)
        self.refresh_button = QPushButton("Обновить")
        self.refresh_button.setObjectName("secondaryBtn")
        self.refresh_button.setToolTip("Перечитать записи из файла базы данных")
        self.refresh_button.clicked.connect(self.refresh_tables)
        refresh_row.addWidget(self.refresh_button)
        refresh_row.addStretch()
        header_layout.addLayout(refresh_row)

        top_row.addWidget(header_card, stretch=2)

        self.total_card_value = QLabel("0")
        self.watched_card_value = QLabel("0")
        self.shown_card_value = QLabel("0")

        for caption, val_label, accent in [
            ("ВСЕГО", self.total_card_value, "#e09f3e"),
            ("ПРОСМОТРЕНО", self.watched_card_value, "#4ec994"),
            ("ПОКАЗАНО", self.shown_card_value, "#7aa2f7"),
        ]:
            card = QFrame()
            card.setObjectName("metricCard")
            card.setStyleSheet(
                f"QFrame#metricCard {{ border-left: 4px solid {accent}; }}"
            )
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(12, 10, 12, 10)
            card_layout.setSpacing(2)

            lbl_title = QLabel(caption)
            lbl_title.setObjectName("metricCaption")
            val_label.setObjectName("metricValue")

            card_layout.addWidget(lbl_title)
            card_layout.addStretch()
            card_layout.addWidget(val_label)
            top_row.addWidget(card, stretch=1)

        layout.addLayout(top_row)

        form_card = QFrame()
        form_card.setObjectName("card")
        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(14, 12, 14, 12)
        form_layout.setSpacing(8)

        form_header = QHBoxLayout()
        form_title = QLabel("Добавить фильм или сериал")
        form_title.setObjectName("sectionTitle")
        form_header.addWidget(form_title)
        form_header.addStretch()

        self.clear_inputs_button = QPushButton("Очистить")
        self.clear_inputs_button.setObjectName("ghostBtn")
        self.clear_inputs_button.clicked.connect(self.clear_form)
        form_header.addWidget(self.clear_inputs_button)
        form_layout.addLayout(form_header)

        top_inputs = QHBoxLayout()
        top_inputs.setSpacing(8)
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Название (например: Дюна)")
        top_inputs.addWidget(self.title_input, stretch=3)

        self.year_input = QLineEdit()
        self.year_input.setPlaceholderText("Год (1888–2026)")
        self.year_input.setFixedWidth(135)
        top_inputs.addWidget(self.year_input)

        self.genre_input = QComboBox()
        self.genre_input.setEditable(True)
        self.genre_input.addItems(GENRES)
        self.genre_input.setMinimumWidth(145)
        top_inputs.addWidget(self.genre_input)

        self.type_input = QComboBox()
        self.type_input.addItems(["Фильм", "Сериал"])
        self.type_input.setFixedWidth(105)
        top_inputs.addWidget(self.type_input)
        form_layout.addLayout(top_inputs)

        bottom_inputs = QHBoxLayout()
        bottom_inputs.setSpacing(10)
        self.watched_input = QCheckBox("Уже просмотрено")
        bottom_inputs.addWidget(self.watched_input)

        bottom_inputs.addStretch()

        self.add_button = QPushButton("+ Добавить в каталог")
        self.add_button.setObjectName("accentBtn")
        self.add_button.clicked.connect(self.add_movie)
        bottom_inputs.addWidget(self.add_button)

        form_layout.addLayout(bottom_inputs)
        layout.addWidget(form_card)

        self.title_input.returnPressed.connect(self.year_input.setFocus)
        self.year_input.returnPressed.connect(self.add_movie)

        catalog_card = QFrame()
        catalog_card.setObjectName("card")
        catalog_layout = QVBoxLayout(catalog_card)
        catalog_layout.setContentsMargins(14, 12, 14, 12)
        catalog_layout.setSpacing(8)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(8)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по названию...")
        self.search_input.textChanged.connect(self.apply_filters)
        filter_row.addWidget(self.search_input, stretch=2)

        self.filter_genre = QComboBox()
        self.filter_genre.addItems(["Все жанры", *GENRES])
        self.filter_genre.currentIndexChanged.connect(self.apply_filters)
        filter_row.addWidget(self.filter_genre)

        self.filter_status = QComboBox()
        self.filter_status.addItems(["Все", "Просмотрено", "Не просмотрено"])
        self.filter_status.currentIndexChanged.connect(self.apply_filters)
        filter_row.addWidget(self.filter_status)

        self.reset_filters_button = QPushButton("Сбросить")
        self.reset_filters_button.setObjectName("ghostBtn")
        self.reset_filters_button.clicked.connect(self.reset_filters)
        filter_row.addWidget(self.reset_filters_button)
        catalog_layout.addLayout(filter_row)

        self.movies_table = self.make_table(["ID", "Название", "Год", "Жанр", "Формат", "Статус"])
        self.movies_table.setMinimumHeight(250)
        catalog_layout.addWidget(self.movies_table, stretch=1)

        actions_row = QHBoxLayout()
        actions_row.setSpacing(8)
        self.toggle_button = QPushButton("Сменить статус")
        self.toggle_button.setObjectName("secondaryBtn")
        self.toggle_button.clicked.connect(self.toggle_watched)
        actions_row.addWidget(self.toggle_button)

        self.delete_button = QPushButton("Удалить запись")
        self.delete_button.setObjectName("dangerBtn")
        self.delete_button.clicked.connect(self.delete_movie)
        actions_row.addWidget(self.delete_button)

        actions_row.addStretch()

        self.result = QLabel("")
        self.result.setObjectName("statusMsg")
        actions_row.addWidget(self.result)

        catalog_layout.addLayout(actions_row)
        layout.addWidget(catalog_card, stretch=1)

        self.setStyleSheet("""
            QMainWindow, QWidget, QScrollArea {
                background-color: #12151c;
                color: #eef1f7;
                font-size: 13px;
            }
            QFrame#card {
                background-color: #1a1f2b;
                border: 1px solid #2b3244;
                border-radius: 10px;
            }
            QFrame#metricCard {
                background-color: #1a1f2b;
                border: 1px solid #2b3244;
                border-radius: 8px;
            }
            QLabel {
                background: transparent;
                color: #eef1f7;
            }
            QLabel#title {
                font-size: 18px;
                font-weight: 700;
                letter-spacing: 0.8px;
                color: #f4b956;
            }
            QLabel#sectionTitle {
                font-size: 13px;
                font-weight: 700;
                color: #dce2ee;
            }
            QLabel#muted {
                color: #9aa4b8;
                font-size: 12px;
            }
            QLabel#metricCaption {
                color: #8f99ad;
                font-size: 11px;
                font-weight: 700;
            }
            QLabel#metricValue {
                color: #ffffff;
                font-size: 22px;
                font-weight: 700;
            }
            QLabel#statusMsg {
                color: #f4b956;
                font-weight: 600;
            }
            QLineEdit, QComboBox {
                color: #eef1f7;
                background-color: #12151c;
                border: 1px solid #343d52;
                border-radius: 6px;
                padding: 6px 8px;
            }
            QLineEdit:focus, QComboBox:focus {
                border-color: #e09f3e;
            }
            QComboBox QAbstractItemView {
                color: #eef1f7;
                background-color: #1a1f2b;
                selection-background-color: #e09f3e;
                selection-color: #12151c;
                border: 1px solid #343d52;
            }
            QCheckBox {
                color: #dce2ee;
                spacing: 6px;
            }
            QTableWidget {
                background-color: #12151c;
                alternate-background-color: #161a24;
                color: #eef1f7;
                gridline-color: #252c3d;
                border: 1px solid #2b3244;
                border-radius: 6px;
                selection-background-color: #362c1c;
                selection-color: #f8c66c;
            }
            QHeaderView::section {
                color: #c5cde0;
                background-color: #222838;
                padding: 7px 8px;
                border: none;
                border-bottom: 1px solid #343d52;
                border-right: 1px solid #2b3244;
                font-weight: 600;
            }
            QPushButton#accentBtn {
                color: #12151c;
                background-color: #e09f3e;
                font-weight: 700;
                border: none;
                border-radius: 6px;
                padding: 7px 14px;
            }
            QPushButton#accentBtn:hover {
                background-color: #f0b14d;
            }
            QPushButton#secondaryBtn {
                color: #eef1f7;
                background-color: #262d3f;
                border: 1px solid #3a445c;
                border-radius: 6px;
                padding: 7px 14px;
            }
            QPushButton#secondaryBtn:hover {
                background-color: #303950;
            }
            QPushButton#ghostBtn {
                color: #b7c0d4;
                background-color: transparent;
                border: 1px solid #2f374b;
                border-radius: 6px;
                padding: 5px 10px;
            }
            QPushButton#ghostBtn:hover {
                background-color: #222838;
                color: #eef1f7;
            }
            QPushButton#dangerBtn {
                color: #ffd6d6;
                background-color: #3a1e24;
                border: 1px solid #6b313c;
                border-radius: 6px;
                padding: 7px 14px;
            }
            QPushButton#dangerBtn:hover {
                background-color: #4d252d;
            }
        """)

        self.connect_sqlite()

    def make_table(self, headers: List[str]) -> QTableWidget:
        table = QTableWidget(0, len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setAlternatingRowColors(True)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        table.verticalHeader().hide()

        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        table.setColumnWidth(0, 60)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        table.setColumnWidth(2, 75)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        table.setColumnWidth(3, 130)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        table.setColumnWidth(4, 100)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        table.setColumnWidth(5, 135)
        return table

    def connect_sqlite(self) -> None:
        try:
            db = MovieDatabase(SQLITE_FILE, SCHEMA_FILE)
            db.create_tables()
            genres, movies = db.read_data()
        except Exception as error:
            QMessageBox.critical(self, "Ошибка базы данных", str(error))
            return

        self.database = db
        self.show_data(genres, movies)

    def clear_form(self) -> None:
        self.title_input.clear()
        self.year_input.clear()
        self.genre_input.setCurrentIndex(0)
        self.type_input.setCurrentIndex(0)
        self.watched_input.setChecked(False)
        self.title_input.setFocus()

    def reset_filters(self) -> None:
        self.search_input.clear()
        self.filter_genre.setCurrentIndex(0)
        self.filter_status.setCurrentIndex(0)
        self.apply_filters()

    def show_data(self, db_genres: List[str], movies: List[Tuple]) -> None:
        self.all_movies = list(movies)

        current_filter = self.filter_genre.currentText()
        merged_genres = list(dict.fromkeys([*GENRES, *db_genres]))

        self.filter_genre.blockSignals(True)
        self.filter_genre.clear()
        self.filter_genre.addItems(["Все жанры", *merged_genres])
        idx = self.filter_genre.findText(current_filter)
        self.filter_genre.setCurrentIndex(idx if idx >= 0 else 0)
        self.filter_genre.blockSignals(False)

        self.apply_filters()

    def apply_filters(self) -> None:
        query = self.search_input.text().strip().lower()
        genre_filter = self.filter_genre.currentText()
        status_filter = self.filter_status.currentText()

        filtered = []
        for row in self.all_movies:
            title = str(row[1])
            genre_name = str(row[3])
            watched = bool(row[5])

            if query and query not in title.lower():
                continue
            if genre_filter != "Все жанры" and genre_name != genre_filter:
                continue
            if status_filter == "Просмотрено" and not watched:
                continue
            if status_filter == "Не просмотрено" and watched:
                continue
            filtered.append(row)

        self.visible_movies = filtered
        self.movies_table.setRowCount(len(filtered))
        for i, row in enumerate(filtered):
            watched = bool(row[5])
            status_text = "Просмотрено" if watched else "Не просмотрено"
            display_values = [row[0], row[1], row[2], row[3], row[4], status_text]
            for j, value in enumerate(display_values):
                item = QTableWidgetItem(str(value))
                if j in (0, 2, 4, 5):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if j == 5:
                    item.setForeground(
                        QColor("#4ec994") if watched else QColor("#9aa4b8")
                    )
                self.movies_table.setItem(i, j, item)

        total_count = len(self.all_movies)
        watched_count = sum(1 for row in self.all_movies if bool(row[5]))
        self.total_card_value.setText(str(total_count))
        self.watched_card_value.setText(str(watched_count))
        self.shown_card_value.setText(str(len(filtered)))

    def refresh_tables(self) -> None:
        if self.database is None:
            return
        try:
            genres, movies = self.database.read_data()
        except Exception as error:
            QMessageBox.warning(self, "Ошибка чтения", str(error))
            return
        self.show_data(genres, movies)
        self.result.setText("Данные обновлены")

    def add_movie(self) -> None:
        if self.database is None:
            return

        title = self.title_input.text().strip()
        if not title or len(title) > 150 or "\x00" in title:
            QMessageBox.warning(self, "Ошибка", "Введите название фильма или сериала (до 150 символов).")
            return

        genre = self.genre_input.currentText().strip()
        if not genre or len(genre) > 80 or "\x00" in genre:
            QMessageBox.warning(self, "Ошибка", "Введите или выберите жанр (до 80 символов).")
            return

        try:
            release_year = int(self.year_input.text().strip())
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Год выхода должен быть целым числом.")
            return

        if not (1888 <= release_year <= 2026):
            QMessageBox.warning(self, "Ошибка", "Укажите год выхода от 1888 до 2026.")
            return

        media_type = self.type_input.currentText()
        watched = self.watched_input.isChecked()

        try:
            self.database.add_movie(title, release_year, genre, media_type, watched)
        except Exception as error:
            QMessageBox.warning(self, "Ошибка сохранения", str(error))
            return

        self.clear_form()
        self.result.setText(f"Добавлено: «{title}»")
        self.refresh_tables()
        self.movies_table.clearSelection()

    def toggle_watched(self) -> None:
        if self.database is None:
            return
        index = self.movies_table.currentRow()
        if index < 0 or index >= len(self.visible_movies):
            QMessageBox.warning(self, "Ошибка", "Выберите фильм в таблице.")
            return

        movie_id = self.visible_movies[index][0]
        movie_title = self.visible_movies[index][1]
        current_watched = bool(self.visible_movies[index][5])

        try:
            self.database.toggle_watched(movie_id, current_watched)
        except Exception as error:
            QMessageBox.warning(self, "Ошибка обновления", str(error))
            return

        self.result.setText(f"Обновлён статус: «{movie_title}»")
        self.refresh_tables()

    def delete_movie(self) -> None:
        if self.database is None:
            return
        index = self.movies_table.currentRow()
        if index < 0 or index >= len(self.visible_movies):
            QMessageBox.warning(self, "Ошибка", "Выберите фильм в таблице.")
            return

        movie_id = self.visible_movies[index][0]
        movie_title = self.visible_movies[index][1]
        try:
            self.database.delete_movie(movie_id)
        except Exception as error:
            QMessageBox.warning(self, "Ошибка удаления", str(error))
            return

        self.result.setText(f"Удалено: «{movie_title}»")
        self.refresh_tables()

    def closeEvent(self, event) -> None:
        if self.database is not None:
            self.database.close()
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MovieCatalog()
    window.show()
    sys.exit(app.exec())