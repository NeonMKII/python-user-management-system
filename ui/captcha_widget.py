
import random
import tkinter as tk

from PIL import Image, ImageTk


class CaptchaWidget(tk.Frame):
    def __init__(self, parent, image_path):
        super().__init__(parent)

        self.order = list(range(9))
        self.selected = None
        self.buttons = []
        self.tile_images = []

        image = Image.open(image_path).convert("RGB")
        image = image.resize((300, 300))

        # Разрезаем изображение на 9 плиток.
        for row in range(3):
            for col in range(3):
                left = col * 100
                top = row * 100

                tile = image.crop((
                    left,
                    top,
                    left + 100,
                    top + 100
                ))

                self.tile_images.append(
                    ImageTk.PhotoImage(tile)
                )

        # Создаём 9 кнопок.
        for index in range(9):
            button = tk.Button(
                self,
                command=lambda i=index: self.select_tile(i),
                width=100,
                height=100,
                padx=0,
                pady=0
            )

            button.grid(
                row=index // 3,
                column=index % 3,
                padx=2,
                pady=2
            )

            self.buttons.append(button)

        self.reset()

    def reset(self):
        # Перемешиваем, пока порядок не станет неправильным.
        while True:
            self.order = list(range(9))
            random.shuffle(self.order)

            if self.order != list(range(9)):
                break

        self.selected = None
        self.update_tiles()

    def update_tiles(self):
        for position, tile_number in enumerate(self.order):
            self.buttons[position].config(
                image=self.tile_images[tile_number],
                relief=tk.RAISED
            )

        if self.selected is not None:
            self.buttons[self.selected].config(
                relief=tk.SUNKEN
            )

    def select_tile(self, position):
        if self.selected is None:
            self.selected = position
            self.update_tiles()
            return

        first = self.selected
        second = position

        if first != second:
            self.order[first], self.order[second] = (
                self.order[second],
                self.order[first]
            )

        self.selected = None
        self.update_tiles()

    def is_solved(self):
        return self.order == list(range(9))
