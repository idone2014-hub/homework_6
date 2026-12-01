import sys
import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class DiceApp(QWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle('Dice Rolling - Monte Carlo Distribution')
        self.resize(860, 500)

        self.dice_pixmaps = []
        for i in range(1, 7):
            pixmap = QPixmap(f'Dice-{i}.png')
            pixmap = pixmap.scaled(
                85, 85, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            self.dice_pixmaps.append(pixmap)

        self.sums = list(range(2, 13))
        self.counts = [0] * 11

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        left_layout = QVBoxLayout()
        left_layout.setAlignment(Qt.AlignTop)
        left_layout.setSpacing(12)

        self.throw_btn = QPushButton('Throw the Dice')
        self.throw_btn.setFixedHeight(44)
        self.throw_btn.setStyleSheet(
            'font-size: 14px; font-weight: bold; background-color: #2b6cb0; color: white; border-radius: 6px;'
        )
        self.throw_btn.clicked.connect(self.throw_dice)

        self.throw_1000_btn = QPushButton('Roll 1,000 Times (Monte Carlo)')
        self.throw_1000_btn.setFixedHeight(44)
        self.throw_1000_btn.setStyleSheet(
            'font-size: 13px; font-weight: bold; background-color: #2f855a; color: white; border-radius: 6px;'
        )
        self.throw_1000_btn.clicked.connect(self.throw_1000_dice)

        self.reset_btn = QPushButton('Start Over')
        self.reset_btn.setFixedHeight(40)
        self.reset_btn.setStyleSheet(
            'font-size: 13px; background-color: #e2e8f0; color: #1a202c; border-radius: 6px;'
        )
        self.reset_btn.clicked.connect(self.start_over)

        dice_layout = QHBoxLayout()
        dice_layout.setSpacing(12)

        self.die1_label = QLabel()
        self.die1_label.setFixedSize(95, 95)
        self.die1_label.setAlignment(Qt.AlignCenter)
        self.die1_label.setStyleSheet(
            'border: 2px solid #cbd5e0; border-radius: 10px; background-color: #f8fafc;'
        )

        self.die2_label = QLabel()
        self.die2_label.setFixedSize(95, 95)
        self.die2_label.setAlignment(Qt.AlignCenter)
        self.die2_label.setStyleSheet(
            'border: 2px solid #cbd5e0; border-radius: 10px; background-color: #f8fafc;'
        )

        dice_layout.addWidget(self.die1_label)
        dice_layout.addWidget(self.die2_label)

        self.stats_label = QLabel('Total Rolls: 0\nAverage Sum: - (Expected: 7.00)')
        self.stats_label.setAlignment(Qt.AlignCenter)
        self.stats_label.setStyleSheet(
            'font-size: 13px; color: #2d3748; background-color: #edf2f7; padding: 10px; border-radius: 8px;'
        )

        left_layout.addWidget(self.throw_btn)
        left_layout.addWidget(self.throw_1000_btn)
        left_layout.addWidget(self.reset_btn)
        left_layout.addSpacing(8)
        left_layout.addLayout(dice_layout)
        left_layout.addSpacing(8)
        left_layout.addWidget(self.stats_label)

        self.figure = Figure(figsize=(5.5, 4.2))
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)

        main_layout.addLayout(left_layout)
        main_layout.addWidget(self.canvas, stretch=1)

        self.update_plot()

    def throw_dice(self):
        rolls = np.random.randint(1, 7, 2)
        d1, d2 = int(rolls[0]), int(rolls[1])

        self.die1_label.setPixmap(self.dice_pixmaps[d1 - 1])
        self.die2_label.setPixmap(self.dice_pixmaps[d2 - 1])

        total = d1 + d2
        self.counts[total - 2] += 1

        self.update_plot()

    def throw_1000_dice(self):
        d1 = np.random.randint(1, 7, 1000)
        d2 = np.random.randint(1, 7, 1000)

        self.die1_label.setPixmap(self.dice_pixmaps[int(d1[-1]) - 1])
        self.die2_label.setPixmap(self.dice_pixmaps[int(d2[-1]) - 1])

        totals = d1 + d2
        for s in range(2, 13):
            self.counts[s - 2] += int(np.sum(totals == s))

        self.update_plot()

    def start_over(self):
        self.counts = [0] * 11
        self.die1_label.clear()
        self.die2_label.clear()
        self.update_plot()

    def update_plot(self):
        self.ax.clear()
        self.ax.bar(
            self.sums,
            self.counts,
            color='#3182ce',
            edgecolor='#1a365d',
            width=0.6,
            label='Observed Frequency',
        )

        total_rolls = sum(self.counts)
        if total_rolls > 0:
            x_curve = np.linspace(2, 12, 200)
            y_curve = (total_rolls / 36) * (6 - 0.2 * (x_curve - 7) ** 2)
            self.ax.plot(
                x_curve,
                y_curve,
                color='red',
                linestyle='--',
                linewidth=2,
                label='Parabolic Expected Curve',
            )
            self.ax.legend(loc='upper right')

            avg_sum = np.sum(np.array(self.sums) * np.array(self.counts)) / total_rolls
            self.stats_label.setText(
                f'Total Rolls: {total_rolls}\nAverage Sum: {avg_sum:.2f} (Expected: 7.00)'
            )
            upper_y = max(5, max(self.counts) * 1.2, max(y_curve) * 1.2)
            self.ax.set_ylim(0, upper_y)
            if upper_y <= 12:
                self.ax.set_yticks(range(0, int(upper_y) + 1))
        else:
            self.stats_label.setText('Total Rolls: 0\nAverage Sum: - (Expected: 7.00)')
            self.ax.set_ylim(0, 5)
            self.ax.set_yticks([0, 1, 2, 3, 4, 5])

        self.ax.set_title('Dice Sum Distribution', fontsize=13, pad=10)
        self.ax.set_xlabel('Sum of Dice', fontsize=11)
        self.ax.set_ylabel('Frequency', fontsize=11)
        self.ax.set_xticks(self.sums)
        self.ax.grid(axis='y', alpha=0.3)
        self.figure.tight_layout()
        self.canvas.draw()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = DiceApp()
    window.show()
    sys.exit(app.exec())