import pandas as pd
import numpy as np

# 读取数据
df = pd.read_csv('kw-sample-data.CSV')

# 首先填充category列
df['category_L'] = df['category_L'].ffill()
df['category_S'] = df.groupby('category_L')['category_S'].ffill()

# 按category分组处理keyword列
def process_keyword_group(group):
    # 复制分组数据
    group_copy = group.copy()
    
    # 获取keyword列
    keyword_cols = ['keyword_L', 'keyword_M', 'keyword_S']
    
    # 检查每个keyword列是否全为空
    for i, col in enumerate(keyword_cols):
        if group_copy[col].isna().all():
            # 如果这一列全为空，将其后面的列向左移动
            for j in range(i, len(keyword_cols)-1):
                group_copy[keyword_cols[j]] = group_copy[keyword_cols[j+1]]
                group_copy[keyword_cols[j+1]] = np.nan
    
    # 在组内对keyword列进行前向填充
    group_copy[keyword_cols] = group_copy[keyword_cols].ffill()
    
    return group_copy

# 应用分组处理
df_filled = df.groupby(['category_L', 'category_S']).apply(process_keyword_group).reset_index(drop=True)

print(df_filled)