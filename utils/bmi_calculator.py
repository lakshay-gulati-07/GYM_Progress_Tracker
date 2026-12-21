class BMICalculator:
    @staticmethod
    def calculate_bmi(weight_kg, height_cm):
        if height_cm <= 0:
            return 0
        height_m = height_cm / 100
        return round(weight_kg / (height_m ** 2), 2)

    @staticmethod
    def get_category(bmi):
        if bmi < 18.5:
            return "Underweight"
        elif 18.5 <= bmi < 25:
            return "Normal"
        elif 25 <= bmi < 30:
            return "Overweight"
        else:
            return "Obese"
