# КВЕСТ 3. Готовые проверки из ТЗ. Должно напечатать OK.
from game import reward, damage, add_xp

assert reward('medium', 1) == (20, 10)
assert reward('hard', 7) == (38, 15)
assert reward('easy', 35) == (15, 5)
assert damage('easy') == 5
assert add_xp(1, 90, 20) == (2, 10, True)
assert add_xp(2, 0, 10) == (2, 10, False)
print('OK')
