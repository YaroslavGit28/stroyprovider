from typing import Dict, Any

# Константы
DENSITY_LDSP = 650  # кг/м³ (плотность ЛДСП)
STANDARD_SHEET_AREA = 5.03  # м² (стандартный лист)
MM_TO_M = 1000  # коэффициент перевода мм в м
MM2_TO_M2 = 1000000  # коэффициент перевода мм² в м²

# Коэффициенты толщины материала
THICKNESS_MULTIPLIERS = {
    18: 1.15,
    22: 1.35,
    25: 1.5
}
THICKNESS_EXTRA_MULTIPLIER = 0.05  # за каждый мм свыше 25


def calculate_material_cost(price_per_m2: float, thickness: float, quantity: int, area: float) -> Dict[str, Any]:
    """
    Расчет стоимости материала

    Args:
        price_per_m2: цена за м²
        thickness: толщина в мм
        quantity: количество листов
        area: площадь одного листа в м²

    Returns:
        dict: результаты расчета с ключами: quantity, total_area, volume, weight, total_cost, price_per_m2
    """
    # Коэффициент толщины
    thickness_multiplier = THICKNESS_MULTIPLIERS.get(thickness, 1.0)
    if thickness > 25:
        thickness_multiplier = THICKNESS_MULTIPLIERS.get(25, 1.5) + (thickness - 25) * THICKNESS_EXTRA_MULTIPLIER

    adjusted_price_per_m2 = price_per_m2 * thickness_multiplier
    total_area = quantity * area
    volume = total_area * (thickness / MM_TO_M)  # м³
    weight = volume * DENSITY_LDSP  # кг
    total_cost = round(total_area * adjusted_price_per_m2, 2)

    return {
        'quantity': quantity,
        'total_area': round(total_area, 2),
        'volume': round(volume, 4),
        'weight': round(weight, 2),
        'total_cost': total_cost,
        'price_per_m2': adjusted_price_per_m2
    }


# Константы для расчета шкафа
WARDROBE_COMPLEXITY_FACTORS = {
    'open': 1.8,
    'closed': 2.3,
    'combined_open': 2.5,
    'combined_glass': 3.2
}
WARDROBE_DEFAULT_COMPLEXITY = 2.3
WARDROBE_LEVEL_MULTIPLIER = 0.15  # ±15% за каждый уровень от 3
WARDROBE_DOOR_MULTIPLIER = 0.25  # ±25% за каждую дверь от 2
WARDROBE_ASSEMBLY_PERCENT = 0.3  # 30% за сборку
WARDROBE_HARDWARE_COST_PER_DOOR = 2500
WARDROBE_STANDARD_DIMENSIONS = {'width': 2000, 'depth': 600, 'height': 2200}
WARDROBE_DEFAULT_LEVELS = 3
WARDROBE_DEFAULT_DOORS = 2


def calculate_wardrobe_cost(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Расчет стоимости шкафа

    Args:
        config: словарь с параметрами шкафа (type, levels, doors, material_price, width, depth, height)

    Returns:
        dict: результаты расчета с ключами: base_cost, complexity_factor, assembly_cost, 
              hardware_cost, total, area, size_multiplier
    """
    # Параметры из конфига
    wardrobe_type = config.get('type', 'closed')
    levels = int(config.get('levels', WARDROBE_DEFAULT_LEVELS))
    doors = int(config.get('doors', WARDROBE_DEFAULT_DOORS))
    material_price = float(config.get('material_price', 2095))
    width = float(config.get('width', WARDROBE_STANDARD_DIMENSIONS['width']))
    depth = float(config.get('depth', WARDROBE_STANDARD_DIMENSIONS['depth']))
    height = float(config.get('height', WARDROBE_STANDARD_DIMENSIONS['height']))

    # Коэффициент сложности в зависимости от типа
    complexity_factor = WARDROBE_COMPLEXITY_FACTORS.get(
        wardrobe_type, 
        WARDROBE_DEFAULT_COMPLEXITY
    )

    # Корректировка за уровни
    level_multiplier = 1 + ((levels - WARDROBE_DEFAULT_LEVELS) * WARDROBE_LEVEL_MULTIPLIER)

    # Корректировка за двери
    door_multiplier = 1 + ((doors - WARDROBE_DEFAULT_DOORS) * WARDROBE_DOOR_MULTIPLIER)

    # Расчет площади шкафа: 2*(ширина*высота) + 2*(глубина*высота) + ширина*глубина
    area = (2 * (width * height) + 2 * (depth * height) + (width * depth)) / MM2_TO_M2  # в м²

    # Коэффициент размера (относительно стандартного)
    standard_volume = (
        WARDROBE_STANDARD_DIMENSIONS['width'] * 
        WARDROBE_STANDARD_DIMENSIONS['depth'] * 
        WARDROBE_STANDARD_DIMENSIONS['height']
    )
    current_volume = width * depth * height
    size_multiplier = current_volume / standard_volume

    base_cost = material_price * complexity_factor * level_multiplier * door_multiplier * size_multiplier
    assembly_cost = base_cost * WARDROBE_ASSEMBLY_PERCENT
    hardware_cost = WARDROBE_HARDWARE_COST_PER_DOOR * doors

    total = round(base_cost + assembly_cost + hardware_cost)

    return {
        'base_cost': round(base_cost),
        'complexity_factor': complexity_factor,
        'assembly_cost': round(assembly_cost),
        'hardware_cost': hardware_cost,
        'total': total,
        'area': round(area, 2),
        'size_multiplier': round(size_multiplier, 2)
    }


# Константы для расчета стола
TABLE_LEGS_PRICES = {
    'black': 2400,
    'white': 2400,
    'chrome': 2800,
    'brown': 2600,
    'gray': 2500,
    'silver': 2700,
    'gold': 3200,
    'walnut': 2900
}
TABLE_DEFAULT_LEGS_COST = 2400
TABLE_DRAWER_COST = 800
TABLE_DRAWER_EXTRA_COST = 300  # за каждый ящик свыше 2
TABLE_ASSEMBLY_COSTS = {
    'writing': 1500,
    'computer': 1500,
    'dining': 1800,
    'office': 2000
}
TABLE_DEFAULT_ASSEMBLY_COST = 1500
TABLE_DEFAULT_DRAWERS = 2


def calculate_table_cost(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Расчет стоимости стола

    Args:
        config: словарь с параметрами стола (type, drawers, material_price, legs_color, width, depth, height)

    Returns:
        dict: результаты расчета с ключами: top_cost, legs_cost, drawer_cost, assembly_cost, total, area
    """
    # Параметры из конфига
    table_type = config.get('type', 'computer')
    drawers = int(config.get('drawers', TABLE_DEFAULT_DRAWERS))
    material_price = float(config.get('material_price', 2095))
    legs_color = config.get('legs_color', 'white')
    width = float(config.get('width', 1400))
    depth = float(config.get('depth', 600))
    height = float(config.get('height', 750))

    # Расчет площади столешницы
    area = (width * depth) / MM2_TO_M2  # в м²

    # Стоимость столешницы (относительно стандартного листа)
    top_cost = material_price * (area / STANDARD_SHEET_AREA)

    # Стоимость ножек
    legs_cost = TABLE_LEGS_PRICES.get(legs_color, TABLE_DEFAULT_LEGS_COST)

    # Стоимость ящиков
    drawer_cost = drawers * TABLE_DRAWER_COST

    # Сборка (зависит от сложности)
    assembly_cost = TABLE_ASSEMBLY_COSTS.get(table_type, TABLE_DEFAULT_ASSEMBLY_COST)
    
    if drawers > TABLE_DEFAULT_DRAWERS:
        assembly_cost += TABLE_DRAWER_EXTRA_COST

    total = round(top_cost + legs_cost + drawer_cost + assembly_cost)

    return {
        'top_cost': round(top_cost),
        'legs_cost': legs_cost,
        'drawer_cost': drawer_cost,
        'assembly_cost': assembly_cost,
        'total': total,
        'area': round(area, 2)
    }


# Константы для расчета тумбы
CHEST_MATERIAL_MULTIPLIER = 0.8  # 80% от стоимости листа
CHEST_HARDWARE_BASE_COST = 1800
CHEST_MOBILE_WHEELS_COST = 1200
CHEST_MOBILE_EXTRA_HARDWARE = 400
CHEST_ASSEMBLY_COST = 1200
CHEST_CONFIGURATION_COSTS = {
    '2drawers_1door': 300,
    '1drawer_2doors': 600
}
CHEST_PREMIUM_COLORS = ['glossy_white', 'glossy_black', 'metallic']
CHEST_PREMIUM_COLOR_MULTIPLIER = 1.2
CHEST_SPECIAL_COLORS = ['red', 'blue', 'green', 'burgundy']
CHEST_SPECIAL_COLOR_MULTIPLIER = 1.1


def calculate_chest_cost(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Расчет стоимости тумбы

    Args:
        config: словарь с параметрами тумбы (type, configuration, material_price, color, width, depth, height)

    Returns:
        dict: результаты расчета с ключами: material_cost, hardware_cost, wheels_cost, 
              assembly_cost, color_multiplier, total, area
    """
    # Параметры из конфига
    chest_type = config.get('type', 'stationary')
    configuration = config.get('configuration', '4drawers')
    material_price = float(config.get('material_price', 2095))
    color = config.get('color', 'white')
    width = float(config.get('width', 800))
    depth = float(config.get('depth', 400))
    height = float(config.get('height', 800))

    # Расчет площади тумбы: 2*(ширина*высота) + 2*(глубина*высота) + ширина*глубина
    area = (2 * (width * height) + 2 * (depth * height) + (width * depth)) / MM2_TO_M2  # в м²

    # Базовая стоимость материала (относительно площади)
    material_cost = material_price * (area / STANDARD_SHEET_AREA) * CHEST_MATERIAL_MULTIPLIER

    # Фурнитура
    hardware_base_cost = CHEST_HARDWARE_BASE_COST

    # Колесики для мобильной тумбы
    wheels_cost = 0
    if chest_type == 'mobile':
        wheels_cost = CHEST_MOBILE_WHEELS_COST
        hardware_base_cost += CHEST_MOBILE_EXTRA_HARDWARE

    # Корректировка за конфигурацию
    hardware_cost = hardware_base_cost + CHEST_CONFIGURATION_COSTS.get(configuration, 0)

    # Сборка
    assembly_cost = CHEST_ASSEMBLY_COST

    # Наценка за цвет (если эксклюзивный)
    color_multiplier = 1.0
    if color in CHEST_PREMIUM_COLORS:
        color_multiplier = CHEST_PREMIUM_COLOR_MULTIPLIER
    elif color in CHEST_SPECIAL_COLORS:
        color_multiplier = CHEST_SPECIAL_COLOR_MULTIPLIER

    total = round((material_cost + hardware_cost + wheels_cost + assembly_cost) * color_multiplier)

    return {
        'material_cost': round(material_cost),
        'hardware_cost': hardware_cost,
        'wheels_cost': wheels_cost,
        'assembly_cost': assembly_cost,
        'color_multiplier': color_multiplier,
        'total': total,
        'area': round(area, 2)
    }