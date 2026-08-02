import sys
import os
import unicodedata

def char_width(ch):
    """返回字符在终端/编辑器中的显示宽度：中文/全角=2，英文/数字/半角=1"""
    # east_asian_width 返回值：'F'全角, 'W'宽字符（中文等）, 'H'半角, 'Na'窄, 'N'中立
    width = unicodedata.east_asian_width(ch)
    if width in ('F', 'W'):
        return 2
    else:
        return 1

def wrap_by_width(text, max_width=16):
    """
    将文本按视觉宽度分割，忽略原有换行，每行总宽度 <= max_width
    """
    # 移除所有换行符，把全文变成一行
    clean = text.replace('\r\n', '').replace('\n', '').replace('\r', '')
    
    lines = []
    cur_chars = []   # 当前行字符列表
    cur_width = 0    # 当前行已累计宽度
    
    for ch in clean:
        w = char_width(ch)
        # 如果单个字符宽度就大于 max_width（几乎不可能），单独成行
        if w > max_width:
            if cur_chars:
                lines.append(''.join(cur_chars))
                cur_chars = []
                cur_width = 0
            lines.append(ch)
            continue
        
        # 如果加上当前字符会超过最大宽度，则换行
        if cur_width + w > max_width:
            lines.append(''.join(cur_chars))
            cur_chars = [ch]
            cur_width = w
        else:
            cur_chars.append(ch)
            cur_width += w
    
    # 处理最后一行
    if cur_chars:
        lines.append(''.join(cur_chars))
    
    return '\n'.join(lines)

def main():
    if len(sys.argv) < 2:
        print("用法：python split_width16.py 你的文本文件.txt")
        return
    
    input_file = sys.argv[1]
    if not os.path.isfile(input_file):
        print(f"❌ 文件不存在：{input_file}")
        return
    
    # 生成新文件名，绝对不会覆盖原文件
    base, ext = os.path.splitext(input_file)
    output_file = f"{base}_每行16格{ext}"
    
    try:
        # 只读打开原文件（原文件安全）
        with open(input_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 转换
        result = wrap_by_width(content, max_width=16)
        
        # 写入新文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(result)
        
        # 统计信息
        orig_chars = len(content.replace('\n', '').replace('\r', ''))
        new_lines = len(result.splitlines())
        print(f"✅ 原文件已保留（未做任何修改）：{input_file}")
        print(f"✅ 转换结果已保存至：{output_file}")
        print(f"📊 原有效字符数（不含换行）：{orig_chars}")
        print(f"📊 分割后总行数：{new_lines}")
    
    except UnicodeDecodeError:
        print("❌ 文件编码不是 UTF-8，请把文件另存为 UTF-8 后再试。")
    except Exception as e:
        print(f"❌ 出错：{e}")

if __name__ == "__main__":
    main()