from dataclasses import field
import math

import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


@ft.control
class SciButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_800
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.is_scientific = False
        self.is_degree = True

        self.width = 380
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20

        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=28)
        self.mode_button = ft.Button(
            content="科学モード",
            bgcolor=ft.Colors.BLUE_GREY_700,
            color=ft.Colors.WHITE,
            on_click=self.toggle_mode,
        )
        self.deg_button = SciButton(
            content="DEG",
            bgcolor=ft.Colors.TEAL_700,
            on_click=self.toggle_angle_unit,
        )

        # 科学計算モード時に表示するパネル
        self.scientific_panel = ft.Column(
            visible=False,
            controls=[
                ft.Row(
                    controls=[
                        SciButton(content="sin", on_click=self.button_clicked),
                        SciButton(content="cos", on_click=self.button_clicked),
                        SciButton(content="tan", on_click=self.button_clicked),
                        self.deg_button,
                    ]
                ),
                ft.Row(
                    controls=[
                        SciButton(content="x²", on_click=self.button_clicked),
                        SciButton(content="√", on_click=self.button_clicked),
                        SciButton(content="x^y", on_click=self.button_clicked),
                        SciButton(content="log", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        SciButton(content="ln", on_click=self.button_clicked),
                        SciButton(content="e^x", on_click=self.button_clicked),
                        SciButton(content="π", on_click=self.button_clicked),
                        SciButton(content="n!", on_click=self.button_clicked),
                    ]
                ),
            ],
        )

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.mode_button],
                    alignment=ft.MainAxisAlignment.START,
                ),
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),
                self.scientific_panel,
                ft.Row(
                    controls=[
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(
                            content="0", expand=2, on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )

    def toggle_mode(self, e):
        self.is_scientific = not self.is_scientific
        self.scientific_panel.visible = self.is_scientific
        self.mode_button.content = "標準モード" if self.is_scientific else "科学モード"
        self.update()

    def toggle_angle_unit(self, e):
        self.is_degree = not self.is_degree
        self.deg_button.content = "DEG" if self.is_degree else "RAD"
        self.update()

    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")

        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if data == ".":
                if self.new_operand:
                    self.result.value = "0."
                    self.new_operand = False
                elif "." not in str(self.result.value):
                    self.result.value = str(self.result.value) + "."
            elif self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else:
                self.result.value = str(self.result.value) + data

        elif data in ("+", "-", "*", "/", "x^y"):
            self.result.value = str(
                self.calculate(
                    self.operand1, float(self.result.value), self.operator
                )
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = 0
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data == "=":
            self.result.value = str(
                self.calculate(
                    self.operand1, float(self.result.value), self.operator
                )
            )
            self.reset()

        elif data == "%":
            self.result.value = str(
                self.format_number(float(self.result.value) / 100)
            )
            self.reset()

        elif data == "+/-":
            val = float(self.result.value)
            if val > 0:
                self.result.value = "-" + str(self.result.value)
            elif val < 0:
                self.result.value = str(self.format_number(abs(val)))

        elif data == "π":
            self.result.value = str(self.format_number(math.pi))
            self.new_operand = True

        elif data in ("sin", "cos", "tan", "x²", "√", "log", "ln", "e^x", "n!"):
            self.result.value = str(
                self.calculate_scientific(float(self.result.value), data)
            )
            self.new_operand = True

        self.update()

    def calculate_scientific(self, val, func):
        try:
            if func in ("sin", "cos", "tan"):
                angle = math.radians(val) if self.is_degree else val
                if func == "sin":
                    res = math.sin(angle)
                elif func == "cos":
                    res = math.cos(angle)
                else:
                    if self.is_degree and val % 180 == 90:
                        return "Error"
                    res = math.tan(angle)
                if abs(res) < 1e-12:
                    res = 0.0
                return self.format_number(res)

            elif func == "x²":
                return self.format_number(val**2)

            elif func == "√":
                if val < 0:
                    return "Error"
                return self.format_number(math.sqrt(val))

            elif func == "log":
                if val <= 0:
                    return "Error"
                return self.format_number(math.log10(val))

            elif func == "ln":
                if val <= 0:
                    return "Error"
                return self.format_number(math.log(val))

            elif func == "e^x":
                return self.format_number(math.exp(val))

            elif func == "n!":
                if val < 0 or val % 1 != 0 or val > 170:
                    return "Error"
                return self.format_number(math.factorial(int(val)))

        except (ValueError, OverflowError, ZeroDivisionError):
            return "Error"

    def format_number(self, num):
        if isinstance(num, complex) or math.isnan(num) or math.isinf(num):
            return "Error"
        if isinstance(num, int) and abs(num) < 10**12:
            return num
        cleaned = float(f"{num:.10g}")
        if cleaned.is_integer() and abs(cleaned) < 1e12:
            return int(cleaned)
        return cleaned

    def calculate(self, operand1, operand2, operator):
        try:
            if operator == "+":
                return self.format_number(operand1 + operand2)

            elif operator == "-":
                return self.format_number(operand1 - operand2)

            elif operator == "*":
                return self.format_number(operand1 * operand2)

            elif operator == "/":
                if operand2 == 0:
                    return "Error"
                return self.format_number(operand1 / operand2)

            elif operator == "x^y":
                return self.format_number(operand1**operand2)
        except (ValueError, OverflowError, ZeroDivisionError):
            return "Error"

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "appleの電卓のパクリ"
    calc = CalculatorApp()
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)