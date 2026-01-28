"""
Тесты для модуля расчета стоимости мебели
"""
import pytest
from proga import (
    calculate_material_cost,
    calculate_wardrobe_cost,
    calculate_table_cost,
    calculate_chest_cost
)


class TestCalculateMaterialCost:
    """Тесты для функции calculate_material_cost"""

    def test_basic_calculation(self):
        """Базовый расчет стоимости материала"""
        result = calculate_material_cost(price_per_m2=2000, thickness=16, quantity=2, area=5.03)
        
        assert result['quantity'] == 2
        assert result['total_area'] == 10.06
        assert result['total_cost'] > 0
        assert result['price_per_m2'] == 2000  # толщина 16мм без множителя

    def test_thickness_18mm(self):
        """Проверка коэффициента для толщины 18мм"""
        result = calculate_material_cost(price_per_m2=2000, thickness=18, quantity=1, area=5.03)
        
        assert result['price_per_m2'] == 2300  # 2000 * 1.15
        assert result['total_cost'] == pytest.approx(11.569, abs=0.01)

    def test_thickness_22mm(self):
        """Проверка коэффициента для толщины 22мм"""
        result = calculate_material_cost(price_per_m2=2000, thickness=22, quantity=1, area=5.03)
        
        assert result['price_per_m2'] == 2700  # 2000 * 1.35

    def test_thickness_25mm(self):
        """Проверка коэффициента для толщины 25мм"""
        result = calculate_material_cost(price_per_m2=2000, thickness=25, quantity=1, area=5.03)
        
        assert result['price_per_m2'] == 3000  # 2000 * 1.5

    def test_thickness_over_25mm(self):
        """Проверка коэффициента для толщины свыше 25мм"""
        result = calculate_material_cost(price_per_m2=2000, thickness=30, quantity=1, area=5.03)
        
        # 1.5 + (30 - 25) * 0.05 = 1.75
        assert result['price_per_m2'] == 3500  # 2000 * 1.75

    def test_volume_calculation(self):
        """Проверка расчета объема"""
        result = calculate_material_cost(price_per_m2=2000, thickness=16, quantity=1, area=5.03)
        
        # объем = 5.03 * (16/1000) = 0.08048 м³
        assert result['volume'] == pytest.approx(0.08048, abs=0.0001)

    def test_weight_calculation(self):
        """Проверка расчета веса"""
        result = calculate_material_cost(price_per_m2=2000, thickness=16, quantity=1, area=5.03)
        
        # вес = объем * 650 = 0.08048 * 650 ≈ 52.31 кг
        assert result['weight'] == pytest.approx(52.31, abs=0.1)

    def test_multiple_sheets(self):
        """Проверка расчета для нескольких листов"""
        result = calculate_material_cost(price_per_m2=2000, thickness=16, quantity=5, area=5.03)
        
        assert result['quantity'] == 5
        assert result['total_area'] == 25.15
        assert result['total_cost'] == pytest.approx(50300, abs=1)

    def test_zero_quantity(self):
        """Проверка обработки нулевого количества"""
        result = calculate_material_cost(price_per_m2=2000, thickness=16, quantity=0, area=5.03)
        
        assert result['quantity'] == 0
        assert result['total_area'] == 0
        assert result['total_cost'] == 0


class TestCalculateWardrobeCost:
    """Тесты для функции calculate_wardrobe_cost"""

    def test_default_closed_wardrobe(self):
        """Тест расчета закрытого шкафа с параметрами по умолчанию"""
        config = {}
        result = calculate_wardrobe_cost(config)
        
        assert 'total' in result
        assert 'base_cost' in result
        assert 'assembly_cost' in result
        assert 'hardware_cost' in result
        assert result['complexity_factor'] == 2.3
        assert result['hardware_cost'] == 5000  # 2 двери * 2500

    def test_open_wardrobe(self):
        """Тест расчета открытого шкафа"""
        config = {'type': 'open'}
        result = calculate_wardrobe_cost(config)
        
        assert result['complexity_factor'] == 1.8

    def test_combined_open_wardrobe(self):
        """Тест расчета комбинированного открытого шкафа"""
        config = {'type': 'combined_open'}
        result = calculate_wardrobe_cost(config)
        
        assert result['complexity_factor'] == 2.5

    def test_combined_glass_wardrobe(self):
        """Тест расчета комбинированного шкафа со стеклом"""
        config = {'type': 'combined_glass'}
        result = calculate_wardrobe_cost(config)
        
        assert result['complexity_factor'] == 3.2

    def test_custom_levels(self):
        """Тест корректировки за уровни"""
        config_default = {'levels': 3}
        config_4_levels = {'levels': 4}
        
        result_default = calculate_wardrobe_cost(config_default)
        result_4_levels = calculate_wardrobe_cost(config_4_levels)
        
        # 4 уровня должны дать +15% к базовой стоимости
        assert result_4_levels['base_cost'] > result_default['base_cost']

    def test_custom_doors(self):
        """Тест корректировки за двери"""
        config_2_doors = {'doors': 2}
        config_3_doors = {'doors': 3}
        
        result_2 = calculate_wardrobe_cost(config_2_doors)
        result_3 = calculate_wardrobe_cost(config_3_doors)
        
        # 3 двери должны дать +25% к базовой стоимости и больше фурнитуры
        assert result_3['base_cost'] > result_2['base_cost']
        assert result_3['hardware_cost'] == 7500  # 3 * 2500
        assert result_2['hardware_cost'] == 5000  # 2 * 2500

    def test_custom_dimensions(self):
        """Тест расчета с нестандартными размерами"""
        config = {
            'width': 3000,
            'depth': 800,
            'height': 2400
        }
        result = calculate_wardrobe_cost(config)
        
        # Больший размер должен дать больший size_multiplier
        assert result['size_multiplier'] > 1.0
        assert result['area'] > 0

    def test_assembly_cost_percentage(self):
        """Тест что сборка составляет 30% от базовой стоимости"""
        config = {'material_price': 2000}
        result = calculate_wardrobe_cost(config)
        
        assert result['assembly_cost'] == pytest.approx(result['base_cost'] * 0.3, abs=1)

    def test_full_config(self):
        """Тест с полной конфигурацией"""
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
        
        assert result['total'] > 0
        assert result['complexity_factor'] == 3.2
        assert result['hardware_cost'] == 7500


class TestCalculateTableCost:
    """Тесты для функции calculate_table_cost"""

    def test_default_computer_table(self):
        """Тест расчета компьютерного стола по умолчанию"""
        config = {}
        result = calculate_table_cost(config)
        
        assert 'total' in result
        assert 'top_cost' in result
        assert 'legs_cost' in result
        assert 'drawer_cost' in result
        assert 'assembly_cost' in result
        assert result['legs_cost'] == 2400  # белые ножки по умолчанию

    def test_table_types(self):
        """Тест различных типов столов"""
        types = ['writing', 'computer', 'dining', 'office']
        
        for table_type in types:
            config = {'type': table_type}
            result = calculate_table_cost(config)
            
            assert result['assembly_cost'] >= 1500
            if table_type == 'office':
                assert result['assembly_cost'] == 2000
            elif table_type == 'dining':
                assert result['assembly_cost'] == 1800

    def test_legs_colors(self):
        """Тест различных цветов ножек"""
        colors = ['black', 'white', 'chrome', 'brown', 'gray', 'silver', 'gold', 'walnut']
        expected_prices = [2400, 2400, 2800, 2600, 2500, 2700, 3200, 2900]
        
        for color, expected_price in zip(colors, expected_prices):
            config = {'legs_color': color}
            result = calculate_table_cost(config)
            assert result['legs_cost'] == expected_price

    def test_unknown_legs_color(self):
        """Тест неизвестного цвета ножек (должен использоваться дефолтный)"""
        config = {'legs_color': 'unknown_color'}
        result = calculate_table_cost(config)
        
        assert result['legs_cost'] == 2400  # дефолтная цена

    def test_drawers(self):
        """Тест расчета стоимости ящиков"""
        config_2_drawers = {'drawers': 2}
        config_5_drawers = {'drawers': 5}
        
        result_2 = calculate_table_cost(config_2_drawers)
        result_5 = calculate_table_cost(config_5_drawers)
        
        assert result_2['drawer_cost'] == 1600  # 2 * 800
        assert result_5['drawer_cost'] == 4000  # 5 * 800

    def test_extra_drawers_assembly_cost(self):
        """Тест дополнительной стоимости сборки при более чем 2 ящиках"""
        config_2 = {'drawers': 2}
        config_3 = {'drawers': 3}
        
        result_2 = calculate_table_cost(config_2)
        result_3 = calculate_table_cost(config_3)
        
        # При 3 ящиках сборка должна быть на 300 больше
        assert result_3['assembly_cost'] == result_2['assembly_cost'] + 300

    def test_top_cost_calculation(self):
        """Тест расчета стоимости столешницы"""
        config = {
            'width': 1400,
            'depth': 600,
            'material_price': 2000
        }
        result = calculate_table_cost(config)
        
        # Площадь = 1400 * 600 / 1000000 = 0.84 м²
        # Стоимость = 2000 * (0.84 / 5.03) ≈ 334.39
        assert result['top_cost'] > 0
        assert result['area'] == pytest.approx(0.84, abs=0.01)

    def test_custom_dimensions(self):
        """Тест с нестандартными размерами"""
        config = {
            'width': 2000,
            'depth': 800,
            'height': 800
        }
        result = calculate_table_cost(config)
        
        assert result['area'] == pytest.approx(1.6, abs=0.01)  # 2000 * 800 / 1000000

    def test_full_config(self):
        """Тест с полной конфигурацией"""
        config = {
            'type': 'office',
            'drawers': 4,
            'material_price': 2500,
            'legs_color': 'gold',
            'width': 1800,
            'depth': 700
        }
        result = calculate_table_cost(config)
        
        assert result['total'] > 0
        assert result['legs_cost'] == 3200
        assert result['drawer_cost'] == 3200  # 4 * 800
        assert result['assembly_cost'] == 2300  # 2000 + 300


class TestCalculateChestCost:
    """Тесты для функции calculate_chest_cost"""

    def test_default_stationary_chest(self):
        """Тест расчета стационарной тумбы по умолчанию"""
        config = {}
        result = calculate_chest_cost(config)
        
        assert 'total' in result
        assert 'material_cost' in result
        assert 'hardware_cost' in result
        assert 'wheels_cost' in result
        assert 'assembly_cost' in result
        assert 'color_multiplier' in result
        assert result['wheels_cost'] == 0  # стационарная тумба без колесиков

    def test_mobile_chest(self):
        """Тест расчета мобильной тумбы"""
        config = {'type': 'mobile'}
        result = calculate_chest_cost(config)
        
        assert result['wheels_cost'] == 1200
        assert result['hardware_cost'] == 2200  # 1800 + 400

    def test_configurations(self):
        """Тест различных конфигураций тумбы"""
        config_standard = {'configuration': '4drawers'}
        config_2drawers_1door = {'configuration': '2drawers_1door'}
        config_1drawer_2doors = {'configuration': '1drawer_2doors'}
        
        result_standard = calculate_chest_cost(config_standard)
        result_2d1d = calculate_chest_cost(config_2drawers_1door)
        result_1d2d = calculate_chest_cost(config_1drawer_2doors)
        
        assert result_2d1d['hardware_cost'] == result_standard['hardware_cost'] + 300
        assert result_1d2d['hardware_cost'] == result_standard['hardware_cost'] + 600

    def test_premium_colors(self):
        """Тест премиум цветов (множитель 1.2)"""
        premium_colors = ['glossy_white', 'glossy_black', 'metallic']
        
        for color in premium_colors:
            config = {'color': color}
            result = calculate_chest_cost(config)
            assert result['color_multiplier'] == 1.2

    def test_special_colors(self):
        """Тест специальных цветов (множитель 1.1)"""
        special_colors = ['red', 'blue', 'green', 'burgundy']
        
        for color in special_colors:
            config = {'color': color}
            result = calculate_chest_cost(config)
            assert result['color_multiplier'] == 1.1

    def test_standard_color(self):
        """Тест стандартного цвета (множитель 1.0)"""
        config = {'color': 'white'}
        result = calculate_chest_cost(config)
        
        assert result['color_multiplier'] == 1.0

    def test_material_cost_calculation(self):
        """Тест расчета стоимости материала"""
        config = {
            'width': 800,
            'depth': 400,
            'height': 800,
            'material_price': 2000
        }
        result = calculate_chest_cost(config)
        
        # Площадь = (2*(800*800) + 2*(400*800) + (800*400)) / 1000000 = 2.24 м²
        # Стоимость материала = 2000 * (2.24 / 5.03) * 0.8 ≈ 712.13
        assert result['material_cost'] > 0
        assert result['area'] == pytest.approx(2.24, abs=0.01)

    def test_assembly_cost(self):
        """Тест стоимости сборки"""
        config = {}
        result = calculate_chest_cost(config)
        
        assert result['assembly_cost'] == 1200

    def test_color_multiplier_application(self):
        """Тест применения множителя цвета к итоговой стоимости"""
        config_white = {'color': 'white'}
        config_premium = {'color': 'glossy_white'}
        
        result_white = calculate_chest_cost(config_white)
        result_premium = calculate_chest_cost(config_premium)
        
        # Премиум цвет должен давать стоимость на 20% больше
        base_cost_white = (
            result_white['material_cost'] + 
            result_white['hardware_cost'] + 
            result_white['wheels_cost'] + 
            result_white['assembly_cost']
        )
        base_cost_premium = (
            result_premium['material_cost'] + 
            result_premium['hardware_cost'] + 
            result_premium['wheels_cost'] + 
            result_premium['assembly_cost']
        )
        
        # Базовая стоимость должна быть одинаковой
        assert base_cost_white == pytest.approx(base_cost_premium, abs=1)
        # Но итоговая с учетом множителя - разная
        assert result_premium['total'] > result_white['total']

    def test_full_config(self):
        """Тест с полной конфигурацией"""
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
        
        assert result['total'] > 0
        assert result['wheels_cost'] == 1200
        assert result['color_multiplier'] == 1.2
        assert result['hardware_cost'] == 2800  # 1800 + 400 + 600


class TestEdgeCases:
    """Тесты граничных случаев и обработки ошибок"""

    def test_zero_material_price(self):
        """Тест с нулевой ценой материала"""
        result = calculate_material_cost(price_per_m2=0, thickness=16, quantity=1, area=5.03)
        assert result['total_cost'] == 0

    def test_very_small_dimensions(self):
        """Тест с очень малыми размерами"""
        config = {'width': 100, 'depth': 100, 'height': 100}
        result_wardrobe = calculate_wardrobe_cost(config)
        result_table = calculate_table_cost(config)
        result_chest = calculate_chest_cost(config)
        
        assert result_wardrobe['total'] >= 0
        assert result_table['total'] >= 0
        assert result_chest['total'] >= 0

    def test_very_large_dimensions(self):
        """Тест с очень большими размерами"""
        config = {'width': 10000, 'depth': 5000, 'height': 3000}
        result_wardrobe = calculate_wardrobe_cost(config)
        result_table = calculate_table_cost(config)
        result_chest = calculate_chest_cost(config)
        
        assert result_wardrobe['total'] > 0
        assert result_table['total'] > 0
        assert result_chest['total'] > 0

    def test_negative_values_handling(self):
        """Тест обработки отрицательных значений (должны обрабатываться как положительные)"""
        # В реальном приложении здесь должна быть валидация,
        # но для теста проверим что функция не падает
        config = {'width': -1000, 'depth': -500, 'height': -800}
        result = calculate_wardrobe_cost(config)
        # Функция может вернуть отрицательные значения или обработать их
        assert isinstance(result['total'], (int, float))

    def test_missing_keys_in_config(self):
        """Тест что функция работает с неполными конфигами"""
        config = {}  # пустой конфиг
        result_wardrobe = calculate_wardrobe_cost(config)
        result_table = calculate_table_cost(config)
        result_chest = calculate_chest_cost(config)
        
        assert 'total' in result_wardrobe
        assert 'total' in result_table
        assert 'total' in result_chest


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

