from numpy.f2py.crackfortran import verbose
# 导入机器学习模型
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from catboost import CatBoostClassifier
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.neural_network import MLPClassifier
from lightgbm import LGBMClassifier
import numpy as np
import pandas as pd
import argparse
import sys
import os
import warnings
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, StratifiedShuffleSplit
from sklearn.metrics import accuracy_score
from tabpfn import TabPFNClassifier
import random # 确保导入了 random


# ================= 1. 配置区域 (Configuration) =================
class ProjectConfig:
    # --- 文件路径设置 ---
    FEATURE_FILE = 'element_features.txt'
    LABEL_FILE = 'label.txt'

    # --- 输出文件设置 ---
    LOG_FILE = 'training_log2.txt'  # 日志文件
    RESULT_IMG = 'accuracy_curve2.png'  # 结果折线图
    RESULT_EXCEL = 'result_data2.xlsx'  # 结果数据表

    # --- 环境设置 ---
    HF_ENDPOINT = "https://hf-mirror.com"
    RANDOM_SEED = 50  # RF(7 32) CAT(7 50)

    # --- 模型获取函数 ---
    @staticmethod
    def get_model():
        # 这里可以方便地修改模型参数
        # return TabPFNClassifier()
        # return RandomForestClassifier(n_estimators=100, max_depth=None, min_samples_split=2, random_state=42)
        return CatBoostClassifier(n_estimators=180,random_state=42)
        # return GradientBoostingClassifier(n_estimators=100, max_depth=None, learning_rate=0.01, random_state=42)
        # return XGBClassifier(n_estimators=100, max_depth=None, learning_rate=0.01, random_state=42)


# 设置环境变量
os.environ["HF_ENDPOINT"] = ProjectConfig.HF_ENDPOINT
warnings.filterwarnings('ignore')


# ================= 2. 日志工具 (Logging Utility) =================
def setup_seed(seed):
    import torch  # 如果未来用到深度学习
    import random
    np.random.seed(seed)
    random.seed(seed)
    os.environ['PYTHONHASHSEED'] = str(seed)  # 禁止hash随机化

    # 如果未来用到 pytorch
    # torch.manual_seed(seed)
    # torch.cuda.manual_seed(seed)
    # torch.cuda.manual_seed_all(seed)
    # torch.backends.cudnn.deterministic = True


# 在 main 函数最开始调用它
class Logger(object):
    def __init__(self, filename=ProjectConfig.LOG_FILE):
        self.terminal = sys.stdout
        self.log = open(filename, "w", encoding='utf-8')

    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
        self.log.flush()

    def flush(self):
        self.terminal.flush()
        self.log.flush()


# 重定向 print 输出
sys.stdout = Logger()


# ================= 3. 数据处理与核心逻辑 =================
def parse_arguments():
    parser = argparse.ArgumentParser(description='Iterative Training Script')
    parser.add_argument('--train_ratio', type=float, default=0.8,
                        help='Training set ratio')
    parser.add_argument('--initial_confidence', type=float, default=0.9,
                        help='Initial confidence threshold')
    parser.add_argument('--iterations', type=int, default=100,
                        help='Total number of iterations')
    parser.add_argument('--confidence_decay', type=float, default=0.01,
                        help='Confidence threshold decay after each iteration')
    args = parser.parse_args()
    return args



def load_data(feature_file, label_file):
    print(f"正在加载数据: {feature_file} ...")
    try:
        X = pd.read_csv(feature_file, sep=',', header=None)
    except Exception:
        print("逗号分隔读取特征失败，尝试制表符...")
        X = pd.read_csv(feature_file, sep='\t', header=None)

    try:
        y = pd.read_csv(label_file, sep=',', header=None)
    except Exception:
        print("逗号分隔读取标签失败，尝试制表符...")
        y = pd.read_csv(label_file, sep='\t', header=None)

    y = y.values.ravel()
    return X, y


def iterative_training(X_train_full, y_train_full, X_val, y_val, X_initial, y_initial,
                       initial_confidence, iterations, confidence_decay):
    # 基准模型训练
    print("-" * 50)
    print("开始训练基准模型 (使用全部训练数据)...")
    full_model = ProjectConfig.get_model()
    full_model.fit(X_train_full, y_train_full)
    full_val_pred = full_model.predict(X_val)
    full_val_score = accuracy_score(y_val, full_val_pred)
    print(f'基准模型准确率: {full_val_score:.4f}')
    # print(full_model.feature_importances_)
    print("-" * 50)

    # 初始化训练集
    X_small = X_initial.copy()
    y_small = y_initial.copy()

    # 初始化剩余数据的索引池
    # 只要这里保持 correct index tracking，后续操作都是安全的
    initial_indices = X_initial.index
    remaining_indices = X_train_full.index.difference(initial_indices).tolist()

    confidence_threshold = initial_confidence
    val_scores = []

    for iteration in range(1, iterations + 1):
        print(f'\n=== 第 {iteration} 次迭代 ===')

        # 1. 训练当前模型
        model = ProjectConfig.get_model()
        model.fit(X_small, y_small)

        # 2. 验证
        val_pred = model.predict(X_val)
        val_score = accuracy_score(y_val, val_pred)
        val_scores.append(val_score)
        print(f'当前验证集准确率: {val_score:.4f} (差异: {val_score - full_val_score:+.4f})')
        print(f'当前训练样本数: {len(X_small)}')

        if not remaining_indices:
            print('所有数据已耗尽，停止迭代。')
            break

        # 3. 计算采样数量
        sample_size = int(0.01 * len(X_train_full))
        sample_size = min(sample_size, len(remaining_indices))
        # 确保至少采样1个
        sample_size = max(1, sample_size)

        # 4. [核心修改] 分层采样逻辑
        # 获取剩余数据对应的标签，用于分层
        y_remaining_current = y_train_full.loc[remaining_indices]

        # 动态种子：保证每次迭代的随机性不同，但整个流程是固定的
        # 使用 iteration 参与种子计算，否则每次切分可能逻辑雷同
        current_iter_seed = ProjectConfig.RANDOM_SEED + iteration

        try:
            sample_indices, _ = train_test_split(
                remaining_indices,
                train_size=sample_size,
                stratify=y_remaining_current,
                random_state=current_iter_seed  # <--- 修改这里：加上 iteration
            )
        except ValueError:
            print("  [警告] 某些类别样本不足，降级为随机采样。")
            # <--- 修改这里：使用 RandomState 确保这里也是固定的
            rng = np.random.RandomState(current_iter_seed)
            sample_indices = rng.choice(remaining_indices, size=sample_size, replace=False)

        # 提取数据
        X_sample = X_train_full.loc[sample_indices]
        y_sample_true = y_train_full.loc[sample_indices]

        # 5. 预测与筛选
        y_proba = model.predict_proba(X_sample)
        y_pred_sample = model.predict(X_sample)
        max_proba = np.max(y_proba, axis=1)

        high_confidence_mask = max_proba >= confidence_threshold

        # 统计索引
        high_conf_indices = X_sample.index[high_confidence_mask]
        low_conf_indices = X_sample.index[~high_confidence_mask]

        # 6. 详细日志输出
        print(f"当前置信度阈值: {confidence_threshold:.4f}")
        print(f"本轮采样总数: {len(X_sample)}")
        print(f"  -> 高置信度样本 (伪标签): {len(high_conf_indices)}")
        print(f"  -> 低置信度样本 (真标签): {len(low_conf_indices)}")

        # 7. 准备添加的数据
        # 高置信度 -> 伪标签
        X_to_add_high = X_sample.loc[high_conf_indices]
        y_to_add_high = pd.Series(y_pred_sample[high_confidence_mask], index=high_conf_indices)

        # 低置信度 -> 真标签
        X_to_add_low = X_sample.loc[low_conf_indices]
        y_to_add_low = y_sample_true.loc[low_conf_indices]

        # 8. 更新训练集
        X_small = pd.concat([X_small, X_to_add_high, X_to_add_low])
        y_small = pd.concat([y_small, y_to_add_high, y_to_add_low])

        # 9. 更新剩余索引池
        # 使用集合操作比列表推导式更快，但在数据量不大时列表推导式更稳定保持顺序
        remaining_indices = [idx for idx in remaining_indices if idx not in sample_indices]

        # 10. 更新阈值
        confidence_threshold = max(0.55, confidence_threshold - confidence_decay)

    return val_scores, full_val_score


def save_list_to_excel_pd(data_list, filename, sheet_name="Sheet1"):
    df = pd.DataFrame(data_list, columns=["Accuracy"])
    try:
        df.to_excel(filename, sheet_name=sheet_name, index=False)
        print(f"结果数据已保存至: {filename}")
    except Exception as e:
        print(f"保存Excel失败: {e}")


def main():
    # 1. 设置全局种子 (最重要的一步)
    setup_seed(ProjectConfig.RANDOM_SEED)
    args = parse_arguments()

    # 1. 加载数据
    X, y = load_data(ProjectConfig.FEATURE_FILE, ProjectConfig.LABEL_FILE)
    y = pd.Series(y)

    if not np.issubdtype(X.dtypes.iloc[0], np.number):
        print("数据非数值，尝试转换...")
        X = X[0].str.split(r'\s+|,', expand=True).astype(float)

    # 2. 初始划分 (分层，并保留索引)
    X_train_full, X_val, y_train_full, y_val = train_test_split(
        X, y,
        train_size=args.train_ratio,
        random_state=ProjectConfig.RANDOM_SEED,
        stratify=y
    )

    # 关键：修复索引对齐
    y_train_full = pd.Series(y_train_full, index=X_train_full.index)
    y_val = pd.Series(y_val, index=X_val.index)

    print(f'训练集大小: {len(X_train_full)}')
    print(f'验证集大小: {len(X_val)}')

    # 3. 获取初始小样本 (分层)
    # 这里的 StratifiedShuffleSplit 返回的是基于位置的索引 (0, 1, 2...)
    # 我们需要将其转换为 pandas 的真实索引
    sss = StratifiedShuffleSplit(n_splits=1, train_size=0.1, random_state=ProjectConfig.RANDOM_SEED)
    small_idx_pos, _ = next(sss.split(X_train_full, y_train_full))  # 获取位置索引

    # 使用 iloc (基于位置) 提取
    X_small_initial = X_train_full.iloc[small_idx_pos]
    y_small_initial = y_train_full.iloc[small_idx_pos]

    print(f'初始小样本大小: {len(X_small_initial)}')

    # 4. 运行迭代训练
    val_scores, full_val_score = iterative_training(
        X_train_full, y_train_full, X_val, y_val, X_small_initial, y_small_initial,
        initial_confidence=args.initial_confidence,
        iterations=args.iterations,
        confidence_decay=args.confidence_decay
    )

    # 5. 绘图与保存
    plt.figure(figsize=(12, 7))
    plt.plot(range(1, len(val_scores) + 1), val_scores, marker='o', label='Iterative Accuracy')
    plt.axhline(y=full_val_score, color='r', linestyle='--', label=f'Full Baseline ({full_val_score:.4f})')
    plt.title('Accuracy over Iterations (Stratified Sampling)')
    plt.xlabel('Iteration')
    plt.ylabel('Validation Accuracy')
    plt.grid(True)
    plt.legend()
    plt.savefig(ProjectConfig.RESULT_IMG)
    print(f"图表已保存至: {ProjectConfig.RESULT_IMG}")

    val_scores.append(full_val_score)
    save_list_to_excel_pd(val_scores, ProjectConfig.RESULT_EXCEL)


if __name__ == '__main__':
    main()
