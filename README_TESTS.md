# Инструкция по запуску тестов

## Установка зависимостей

Установите необходимые пакеты для тестирования:

```bash
pip install -r requirements.txt
```

Или установите вручную:

```bash
pip install pytest pytest-cov
```

## Запуск тестов

### Запуск всех тестов

```bash
pytest test_proga.py -v
```

### Запуск с покрытием кода

```bash
pytest test_proga.py --cov=proga --cov-report=html
```

### Запуск конкретного класса тестов

```bash
pytest test_proga.py::TestCalculateMaterialCost -v
pytest test_proga.py::TestCalculateWardrobeCost -v
pytest test_proga.py::TestCalculateTableCost -v
pytest test_proga.py::TestCalculateChestCost -v
```

### Запуск конкретного теста

```bash
pytest test_proga.py::TestCalculateMaterialCost::test_basic_calculation -v
```

## Структура тестов

Тесты организованы по классам:

- **TestCalculateMaterialCost** - тесты для расчета стоимости материала
  - Базовые расчеты
  - Различные толщины материала (16мм, 18мм, 22мм, 25мм, свыше 25мм)
  - Расчет объема и веса
  - Граничные случаи

- **TestCalculateWardrobeCost** - тесты для расчета стоимости шкафа
  - Различные типы шкафов (открытый, закрытый, комбинированный)
  - Корректировки за уровни и двери
  - Нестандартные размеры
  - Проверка процента сборки

- **TestCalculateTableCost** - тесты для расчета стоимости стола
  - Различные типы столов
  - Различные цвета ножек
  - Расчет ящиков
  - Дополнительная стоимость сборки

- **TestCalculateChestCost** - тесты для расчета стоимости тумбы
  - Стационарные и мобильные тумбы
  - Различные конфигурации
  - Премиум и специальные цвета
  - Расчет стоимости материала

- **TestEdgeCases** - тесты граничных случаев
  - Нулевые значения
  - Очень малые и большие размеры
  - Неполные конфигурации

## Оптимизации кода

В файле `proga.py` были внесены следующие оптимизации:

1. **Добавлены типы** - все функции теперь имеют аннотации типов для лучшей читаемости и поддержки IDE
2. **Вынесены константы** - все магические числа вынесены в константы в начале файла
3. **Улучшена структура** - использование словарей для lookup вместо длинных if-elif цепочек
4. **Удалены неиспользуемые переменные** - переменная `use_custom_size` была удалена
5. **Улучшена читаемость** - код стал более структурированным и понятным

## Примеры использования

### Расчет стоимости материала

```python
from proga import calculate_material_cost

result = calculate_material_cost(
    price_per_m2=2000,
    thickness=18,
    quantity=2,
    area=5.03
)
print(result)
```

### Расчет стоимости шкафа

```python
from proga import calculate_wardrobe_cost

config = {
    'type': 'combined_glass',
    'levels': 4,
    'doors': 3,
    'material_price': 2500,
    'width': 2500,
    'depth': 700,
    'height': 2400
}
result = calculate_wardrobe_cost(config)
print(result)
```

### Расчет стоимости стола

```python
from proga import calculate_table_cost

config = {
    'type': 'office',
    'drawers': 4,
    'material_price': 2500,
    'legs_color': 'gold',
    'width': 1800,
    'depth': 700
}
result = calculate_table_cost(config)
print(result)
```

### Расчет стоимости тумбы

```python
from proga import calculate_chest_cost

config = {
    'type': 'mobile',
    'configuration': '1drawer_2doors',
    'material_price': 2500,
    'color': 'metallic',
    'width': 1000,
    'depth': 500,
    'height': 900
}
result = calculate_chest_cost(config)
print(result)
```

