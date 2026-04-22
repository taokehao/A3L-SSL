# -*- encoding:utf-8 -*-
import itertools

from mendeleev import element
import numpy as np
import math
import csv
from sklearn.cluster import AgglomerativeClustering
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster
import matplotlib.pyplot as plt

def Each_Group_TXT(f):
    combinations = open('./output/source_pairs.txt', 'r').readlines()
    for idx in range(len(f)):
        file = open("./Group/" + str(f[idx]) + ".txt", 'a')
        line = combinations[idx].strip('\n')
        print(line, file=file)
        file.close()


def Calculate_List(calculate_list):
    for idx, num in enumerate(calculate_list):
        if num > 0:
            with open("./Group/" + str(idx+1) + ".txt", 'r') as file1:
                readlines = file1.readlines()
                file2 = open("./Group/Calculate_List.txt", 'a')
                for i in range(num):
                    print(readlines[i].strip('\n'), file=file2)
                file2.close()


if __name__ == '__main__':
    x_data = np.loadtxt('./feature-cluster.txt')
    print("请输入要分的类别数：", end="")
    a = input()  # 20类
    # 创建特征数据进行聚类

    # 下面是画图
    plt.figure(figsize=(20, 6), linewidth=5.0)
    Z = linkage(x_data, method='average', metric='euclidean')
    f = fcluster(Z, t=int(a), criterion='maxclust')  # 聚类，这里t阈值的选择很重要
    # print(f)  # 打印类标签
    for i in f:
        print(i-1)
    p = dendrogram(Z, color_threshold=20.3125)
    plt.savefig('my_cluster_tree.png', dpi=600, bbox_inches='tight')
    plt.show()
    # 放308种组合的分布情况
    resultDistri = []
    # 这个循环是将列表扩充到和种类一样大小
    for i in range(int(a)):
        resultDistri.append(0)
    # 这个循环是将统计308种组合的分布情况
    for i in f:
        resultDistri[i - 1] += 1
    print("261种组合的分布情况:")
    print(resultDistri)
    print("以下是每一类取的数量（15%）:")
    calculate_list = []
    for i in resultDistri:
        calculate_list.append(int(i*0.15))
        print(int(i*0.15))

    # 将每个类别的结构分别放到txt文件中
    # Each_Group_TXT(f)

    # 考虑这一类>10就算10个
    # Calculate_List(calculate_list)

