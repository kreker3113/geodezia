import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QComboBox, 
                             QGroupBox, QFrame)
from PyQt6.QtCore import Qt

class GeodesyScaleApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Геодезический Калькулятор Масштабов")
        self.setMinimumWidth(500)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Title
        title = QLabel("Расчет масштабов для геодезии")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        main_layout.addWidget(title)

        # Scale Selection
        scale_layout = QHBoxLayout()
        scale_layout.addWidget(QLabel("Выберите масштаб (1:X):"))
        self.scale_combo = QComboBox()
        self.scales = [
            "100", "200", "250", "500", "1000", "2000", "2500", 
            "5000", "10000", "20000", "25000", "50000", "100000"
        ]
        self.scale_combo.addItems([f"1 к {s}" for s in self.scales])
        self.scale_combo.setCurrentText("1 к 1000")
        self.scale_combo.currentTextChanged.connect(self.calculate_all)
        scale_layout.addWidget(self.scale_combo)
        main_layout.addLayout(scale_layout)

        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        main_layout.addWidget(line)

        # Map to Ground Section
        map_to_ground_group = QGroupBox("Перевод с карты на местность")
        mtg_layout = QVBoxLayout()
        
        input_row = QHBoxLayout()
        input_row.addWidget(QLabel("Расстояние на карте:"))
        self.map_input = QLineEdit()
        self.map_input.setPlaceholderText("Введите значение")
        self.map_input.textChanged.connect(self.calculate_map_to_ground)
        input_row.addWidget(self.map_input)
        
        self.map_input_unit = QComboBox()
        self.map_input_unit.addItems(["мм", "см", "м"])
        self.map_input_unit.currentTextChanged.connect(self.calculate_map_to_ground)
        input_row.addWidget(self.map_input_unit)
        mtg_layout.addLayout(input_row)

        output_row = QHBoxLayout()
        output_row.addWidget(QLabel("Расстояние на местности:"))
        self.ground_output = QLineEdit()
        self.ground_output.setReadOnly(True)
        self.ground_output.setStyleSheet("background-color: #f0f0f0;")
        output_row.addWidget(self.ground_output)
        
        self.ground_output_unit = QComboBox()
        self.ground_output_unit.addItems(["мм", "см", "м", "км"])
        self.ground_output_unit.setCurrentText("м")
        self.ground_output_unit.currentTextChanged.connect(self.calculate_map_to_ground)
        output_row.addWidget(self.ground_output_unit)
        mtg_layout.addLayout(output_row)
        
        map_to_ground_group.setLayout(mtg_layout)
        main_layout.addWidget(map_to_ground_group)

        # Ground to Map Section
        ground_to_map_group = QGroupBox("Перевод с местности на карту")
        gtm_layout = QVBoxLayout()
        
        input_row_2 = QHBoxLayout()
        input_row_2.addWidget(QLabel("Расстояние на местности:"))
        self.ground_input = QLineEdit()
        self.ground_input.setPlaceholderText("Введите значение")
        self.ground_input.textChanged.connect(self.calculate_ground_to_map)
        input_row_2.addWidget(self.ground_input)
        
        self.ground_input_unit = QComboBox()
        self.ground_input_unit.addItems(["мм", "см", "м", "км"])
        self.ground_input_unit.setCurrentText("м")
        self.ground_input_unit.currentTextChanged.connect(self.calculate_ground_to_map)
        input_row_2.addWidget(self.ground_input_unit)
        gtm_layout.addLayout(input_row_2)

        output_row_2 = QHBoxLayout()
        output_row_2.addWidget(QLabel("Расстояние на карте:"))
        self.map_output = QLineEdit()
        self.map_output.setReadOnly(True)
        self.map_output.setStyleSheet("background-color: #f0f0f0;")
        output_row_2.addWidget(self.map_output)
        
        self.map_output_unit = QComboBox()
        self.map_output_unit.addItems(["мм", "см", "м"])
        self.map_output_unit.setCurrentText("см")
        self.map_output_unit.currentTextChanged.connect(self.calculate_ground_to_map)
        output_row_2.addWidget(self.map_output_unit)
        gtm_layout.addLayout(output_row_2)
        
        ground_to_map_group.setLayout(gtm_layout)
        main_layout.addWidget(ground_to_map_group)

        # Footer info
        info_label = QLabel("Автор: Antigravity Assistant | Геодезические расчеты")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_label.setStyleSheet("color: gray; font-size: 10px; margin-top: 10px;")
        main_layout.addWidget(info_label)

    def get_unit_factor(self, unit):
        factors = {
            "мм": 0.001,
            "см": 0.01,
            "м": 1.0,
            "км": 1000.0
        }
        return factors.get(unit, 1.0)

    def get_scale_denominator(self):
        text = self.scale_combo.currentText()
        # Extract number from "1 к 1000"
        try:
            return float(text.split(" к ")[1])
        except (IndexError, ValueError):
            return 1000.0

    def calculate_map_to_ground(self):
        text = self.map_input.text().replace(",", ".")
        if not text:
            self.ground_output.setText("")
            return
        
        try:
            val = float(text)
            scale = self.get_scale_denominator()
            # Convert input to meters
            val_m = val * self.get_unit_factor(self.map_input_unit.currentText())
            # Result on ground in meters
            ground_m = val_m * scale
            # Convert ground meters to output unit
            output_val = ground_m / self.get_unit_factor(self.ground_output_unit.currentText())
            
            # Formatting: if very small, use scientific, otherwise 4 decimal places
            if output_val < 0.0001 and output_val != 0:
                self.ground_output.setText(f"{output_val:.4e}")
            else:
                self.ground_output.setText(f"{output_val:,.4f}".rstrip('0').rstrip('.'))
        except ValueError:
            self.ground_output.setText("Ошибка ввода")

    def calculate_ground_to_map(self):
        text = self.ground_input.text().replace(",", ".")
        if not text:
            self.map_output.setText("")
            return
        
        try:
            val = float(text)
            scale = self.get_scale_denominator()
            # Convert input to meters
            val_m = val * self.get_unit_factor(self.ground_input_unit.currentText())
            # Result on map in meters
            map_m = val_m / scale
            # Convert map meters to output unit
            output_val = map_m / self.get_unit_factor(self.map_output_unit.currentText())
            
            if output_val < 0.0001 and output_val != 0:
                self.map_output.setText(f"{output_val:.4e}")
            else:
                self.map_output.setText(f"{output_val:,.4f}".rstrip('0').rstrip('.'))
        except ValueError:
            self.map_output.setText("Ошибка ввода")

    def calculate_all(self):
        self.calculate_map_to_ground()
        self.calculate_ground_to_map()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GeodesyScaleApp()
    window.show()
    sys.exit(app.exec())
