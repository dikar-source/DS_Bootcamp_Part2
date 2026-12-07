#!/usr/bin/env python3

import sys                                          # системный модуль, который предоставляет доступ к вводу/выводу
import argparse                                     # импорт стандартного модуля Python для создания интерфейсов командной строки (CLI).
from recipes import RecipeRecommender               # 

'''
Пользователь пишет: python nutritionist.py milk honey jam
Функция забирает слова milk, honey, jam
Возвращает их в виде списка: ['milk', 'honey', 'jam']
'''
def parse_arguments():                              # разбирает команду, которую пользователь ввел в терминале, и извлекает из нее список ингредиентов.
    parser = argparse.ArgumentParser(               # Создаем объект ArgumentParser
        description='Nutritionist — предсказание рейтинга блюда по ингредиентам'
    )                                               # Даем ему описание — это текст, который увидит пользователь при запросе помощи
    parser.add_argument(                            # Добавление аргумента
        'ingredients',                              # имя аргумента
        type=str,                                   # тип данных
        nargs='+',                                  # количество аргументов
        help='Список ингредиентов через пробел (например: milk honey jam)'          # описание для справки
    )
    return parser.parse_args()

'''
Функция получает ингредиент и его пищевую ценность, а возвращает красивый отформатированный текст для вывода на экран.
'''
def format_nutrition_facts(ingredient, facts):      # оформитель информации о пищевой ценности. Она берет "сырые" данные и превращает их в красивый текст для пользователя.
    if facts is None:                               # Проверяем, есть ли данные об этом ингредиенте
        return f"{ingredient}\n   Данные не найдены\n"
    
    lines = [f"{ingredient}"]
    for i, (nutrient, value) in enumerate(facts.items()):           # берем все пары (ключ, значение) из словаря, добавляем счетчик i (0, 1, 2, 3...), распаковываем пару
        if i >= 5:                                                  # выводим 5 ингредиентов, если больше добавляем N
            lines.append(f"   ... и еще {len(facts) - 5} нутриентов")
            break
        lines.append(f"   {nutrient} - {value}% of Daily Value")    # Добавляем строку с информацией о нутриенте.
    return "\n".join(lines) + "\n"

'''
Функция получает список рецептов и возвращает красивый отформатированный текст для вывода на экран.
'''
def format_similar_recipes(recipes):                        # оформитель для списка похожих рецептов. Она берет "сырые" данные о рецептах и превращает их в красивый список для пользователя.
    if not recipes:                                         # проверяем, пустой ли список
        return "   Похожих рецептов не найдено.\n"
    
    lines = []                                              # Создаем пустой список lines. Он будет хранить все строки, которые мы потом склеим.
    for i, recipe in enumerate(recipes, 1):                 # перебираем рецепты с нумерацией, начиная с 1
        lines.append(f"- {recipe['title']}, rating: {recipe['rating']}, URL:")      # Добавляем первую строку с информацией о рецепте.
        lines.append(f"  {recipe['url']}")                                          # Добавляем вторую строку с URL рецепта. Два пробела в начале — для отступа.
    return "\n".join(lines) + "\n"

'''
Получает ингредиенты от пользователя
Проверяет их
Вызывает нужные методы
Выводит результаты
Обрабатывает ошибки
'''
def main():
    args = parse_arguments()                                # получаем аргументы от пользователя
    ingredients = args.ingredients                          # берем список ингредиентов
    
    try:
        recommender = RecipeRecommender()                   # Создаем объект класса RecipeRecommender.
                                                                        # Множества (set) быстрее проверяют наличие элементов; Операция - (разность) работает только с множествами
        available_ingredients = set(recommender.ingredients)            # все ингредиенты в системе
        user_ingredients = set(ingredients)                             # ингредиенты, которые ввел пользователь
        missing_ingredients = user_ingredients - available_ingredients  # разность множеств (то, чего нет в системе)
        
        if missing_ingredients:
            print("\n" + "="*60)
            print("ОШИБКА: НЕИЗВЕСТНЫЕ ИНГРЕДИЕНТЫ")
            print("="*60)
            print(f"Следующие ингредиенты отсутствуют в нашей базе данных:")
            for ing in sorted(missing_ingredients):
                print(f"  - {ing}")
            print("\nДоступные ингредиенты (примеры):")
            example_ingredients = sorted(list(available_ingredients))[:10]
            for ing in example_ingredients:
                print(f"  - {ing}")
            if len(available_ingredients) > 10:
                print(f"  ... и еще {len(available_ingredients) - 10} ингредиентов")
            print("\nПожалуйста, используйте только ингредиенты из списка выше.")
            sys.exit(1)
        
        rating_class = recommender.predict_rating(ingredients)
        
        if rating_class == 'bad':
            forecast_msg = "You might find it tasty, but in our opinion, it is a bad idea to have a dish with that list of ingredients."
        elif rating_class == 'so-so':
            forecast_msg = "This dish could be average. It's not bad, but not great either."
        else:
            forecast_msg = "This is a great combination! We think you will enjoy this dish."
        
        nutrition_facts = recommender.get_nutrition_facts(ingredients)
        similar_recipes = recommender.find_similar_recipes(ingredients, top_n=3)
        
        print("\n" + "="*60)
        print("I. OUR FORECAST")
        print("="*60)
        print(forecast_msg)
        
        print("\n" + "="*60)
        print("II. NUTRITION FACTS")
        print("="*60)
        for ing in ingredients:
            facts = nutrition_facts.get(ing)
            print(format_nutrition_facts(ing, facts))
        
        print("="*60)
        print("III. TOP-3 SIMILAR RECIPES:")
        print("="*60)
        print(format_similar_recipes(similar_recipes))
        
    except FileNotFoundError as e:
        print(f"\nОШИБКА: Не найден файл данных - {e}")
        print("Убедитесь, что все необходимые файлы находятся в папке data/")
        sys.exit(1)
    except Exception as e:
        print(f"\nНЕПРЕДВИДЕННАЯ ОШИБКА: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()