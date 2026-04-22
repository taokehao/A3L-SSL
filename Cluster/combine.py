import pandas as pd
import re
import os


def parse_formula(formula):
    elements = re.findall(r'([A-Z][a-z]*)(\d*)', formula)
    return {elem: int(num) if num else 1 for elem, num in elements}


def multiply_subscripts(formula, factor):
    parsed = parse_formula(formula)
    return format_formula({elem: num * factor for elem, num in parsed.items()})


def combine_formulas(formula1, formula2):
    combined = {}
    for elem, num in parse_formula(formula1).items():
        combined[elem] = combined.get(elem, 0) + num
    for elem, num in parse_formula(formula2).items():
        combined[elem] = combined.get(elem, 0) + num
    return format_formula(combined)


def format_formula(elements_dict):
    sorted_elements = sorted(elements_dict.items())
    return ''.join(f"{elem}{num if num != 1 else ''}" for elem, num in sorted_elements)


# 读取并清洗数据
df = pd.read_excel('./combine.xlsx', header=None)
column1 = df.iloc[:, 0].dropna().astype(str).tolist()
column2 = df.iloc[:, 1].dropna().astype(str).tolist()

# 生成组合数据（同时记录原始组合）
combinations = []
source_pairs = []
seen = set()

for item1 in column1:
    for item2 in column2:
        if item1 != item2:
            try:
                processed = multiply_subscripts(item1, 10)
                combined = combine_formulas(processed, item2)
                formula = f"Li20C10O30{combined}"

                if formula not in seen:
                    seen.add(formula)
                    combinations.append(formula)
                    # 记录原始组合对
                    source_pairs.append(f"{item1} × {item2}")
            except Exception as e:
                print(f"跳过无效组合: {item1} + {item2}，错误: {str(e)}")

# 创建输出目录
os.makedirs('output', exist_ok=True)

# 写入组合结果文件
with open('./output/combinations.txt', 'w') as f:
    f.write("\n".join(combinations))

# 写入原始组合来源文件
with open('./output/source_pairs.txt', 'w') as f:
    f.write("\n".join(source_pairs))

print(f"生成完成！\n组合文件：./output/combinations.txt\n来源文件：./output/source_pairs.txt")