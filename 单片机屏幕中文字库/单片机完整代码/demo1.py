from machine import Pin, SoftI2C
from ssd1306 import SSD1306_I2C
import time
import gc

gc.collect()
i2c = SoftI2C(scl=Pin(0), sda=Pin(1))
oled = SSD1306_I2C(128, 32, i2c, addr=0x3C)
print('初始化完成')

# ---------- 缓存（最多缓存 8 个字符） ----------
CACHE_SIZE = 8
char_cache = {}          # 字符 -> bytearray
cache_order = []         # 记录使用顺序

def to_bin8(val):
    s = bin(val)[2:]
    return '0' * (8 - len(s)) + s

# ---------- 从文件读取单个字符数据（扫描整个文件） ----------
def load_char_from_file(filename, target_char):
    with open(filename, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or not line.startswith('0x'):
                continue
            if '#' not in line:
                continue
            data_part, comment = line.split('#', 1)
            comment = comment.strip()
            if not comment:
                continue
            char = comment[0]          # 取第一个字符
            if char != target_char:
                continue
            # 解析数据
            hex_vals = []
            i = 0
            n = len(data_part)
            while i < n:
                while i < n and data_part[i] in ' ,':
                    i += 1
                if i >= n:
                    break
                if data_part[i] == '0' and i+1 < n and data_part[i+1] in 'xX':
                    i += 2
                j = i
                while j < n and data_part[j] in '0123456789ABCDEFabcdef':
                    j += 1
                if j > i:
                    try:
                        hex_vals.append(int(data_part[i:j], 16))
                    except:
                        pass
                i = j
            if len(hex_vals) not in (16, 32):
                return None
            return bytearray(hex_vals)
    return None

# ---------- 获取字符数据（带缓存） ----------
def get_char_data(filename, char):
    if char in char_cache:
        cache_order.remove(char)
        cache_order.append(char)
        return char_cache[char]
    data = load_char_from_file(filename, char)
    if data is None:
        return None
    if len(char_cache) >= CACHE_SIZE:
        oldest = cache_order.pop(0)
        del char_cache[oldest]
    char_cache[char] = data
    cache_order.append(char)
    return data

# ---------- 显示单个字符 ----------
def display_char(oled, char, x, y, filename='chinese.txt'):
    data = get_char_data(filename, char)
    if data is None:
        return 0
    if len(data) == 32:          # 中文 16x16
        for row in range(16):
            left = to_bin8(data[row])
            right = to_bin8(data[row+16])
            binary = left + right
            for col in range(16):
                if binary[col] == '1':
                    oled.pixel(x + col, y + row, 1)
        return 16
    else:                        # 英文/数字 8x16
        for row in range(16):
            row_bin = to_bin8(data[row])
            for col in range(8):
                if row_bin[col] == '1':
                    oled.pixel(x + col, y + row, 1)
        return 8

def display_text(oled, text, x, y, filename='chinese.txt'):
    cur_x = x
    for ch in text:
        width = display_char(oled, ch, cur_x, y, filename)
        cur_x += width if width > 0 else 16

# ---------- 读取 data.txt ----------

with open('data.txt', 'r') as f:
    lines = f.read().splitlines()


# ---------- 主循环 ----------
idx = 0
while True:
    oled.fill(0)
    display_text(oled, lines[idx % len(lines)], 0, 0)
    display_text(oled, lines[(idx+1) % len(lines)], 0, 16)
    oled.show()
    time.sleep(0)
    idx = (idx + 1) % len(lines)